import uuid
from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from invoices.models import Invoice
from .models import PaymentTransaction, Subscription
from .serializers import PaymentTransactionSerializer, SubscriptionSerializer

PLAN_PRICES = {
    "SINGLE_DOC": Decimal("1000.00"),
    "PRO_MONTHLY": Decimal("10000.00"),
}


class SubscriptionStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        sub, _ = Subscription.objects.get_or_create(user=request.user)
        return Response(SubscriptionSerializer(sub).data)


class InitiateAzamPayView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        plan = str(request.data.get("plan", "SINGLE_DOC")).upper()
        if plan not in PLAN_PRICES:
            plan = "SINGLE_DOC"

        provider = str(request.data.get("provider", "AZAMPAY")).upper()
        phone = str(request.data.get("phone", "")).strip()
        invoice_id = request.data.get("invoice_id")

        invoice_obj = None
        if plan == "SINGLE_DOC":
            if not invoice_id:
                return Response(
                    {"detail": "invoice_id inahitajika kwa kifurushi cha TZS 1,000."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            invoice_obj = Invoice.objects.filter(id=invoice_id, user=request.user).first()
            if not invoice_obj:
                return Response(
                    {"detail": "Invoice haikupatikana."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        amount = PLAN_PRICES[plan]
        prefix = "INVONE" if plan == "SINGLE_DOC" else "INVPRO"
        reference = f"{prefix}-{uuid.uuid4().hex[:10].upper()}"

        tx = PaymentTransaction.objects.create(
            user=request.user,
            invoice=invoice_obj,
            provider=provider,
            reference=reference,
            amount=amount,
            currency="TZS",
            status="PENDING",
        )

        # Kama unatumia sandbox/local dev ya haraka bila kusubiri callback ya nje,
        # unaweza kuunganisha hapa na AzamPay STK Push API halisi (M-Pesa / Tigo / Airtel).
        return Response(
            {
                "reference": reference,
                "plan": plan,
                "phone": phone,
                "invoice_id": str(invoice_obj.id) if invoice_obj else None,
                "amount": str(amount),
                "transaction": PaymentTransactionSerializer(tx).data,
            },
            status=status.HTTP_201_CREATED,
        )


class AzamPayWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        expected_secret = getattr(settings, "AZAMPAY_WEBHOOK_SECRET", "")
        if expected_secret:
            provided_secret = request.headers.get("X-Webhook-Secret", "")
            if provided_secret != expected_secret:
                return Response({"detail": "Invalid webhook secret"}, status=status.HTTP_403_FORBIDDEN)

        reference = request.data.get("reference") or request.data.get("utilityref")
        tx_status = str(request.data.get("status", "")).upper()
        if not reference:
            return Response({"detail": "Missing reference"}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            tx = PaymentTransaction.objects.select_for_update().filter(reference=reference).first()
            if not tx:
                return Response({"detail": "Transaction not found"}, status=status.HTTP_404_NOT_FOUND)

            if tx_status in {"SUCCESS", "COMPLETED", "PAID"} and tx.status != "PAID":
                tx.status = "PAID"
                tx.save(update_fields=["status"])

                is_monthly_pro = (
                    tx.amount >= PLAN_PRICES["PRO_MONTHLY"]
                    or tx.reference.startswith("INVPRO-")
                )
                if is_monthly_pro:
                    sub, _ = Subscription.objects.select_for_update().get_or_create(user=tx.user)
                    sub.plan = Subscription.PLAN_PRO
                    now = timezone.now()
                    base = sub.active_until if (sub.active_until and sub.active_until > now) else now
                    sub.active_until = base + timedelta(days=30)
                    sub.save(update_fields=["plan", "active_until"])

        return Response({"status": "ok"})