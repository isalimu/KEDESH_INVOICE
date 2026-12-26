import uuid
import requests
import logging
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

logger = logging.getLogger(__name__)

PLAN_PRICES = {
    "SINGLE_DOC": Decimal("1000.00"),
    "PRO_MONTHLY": Decimal("10000.00"),
}

# Relay URL ya Kedesh Music (ambayo ina relay_azampay_push)
KEDESH_RELAY_URL = "https://music.kedeshlimited.com/api/relay-azampay-push/"
# au kama ipo kwenye path tofauti, badilisha hapa


def normalize_phone(phone: str) -> str:
    p = str(phone).replace(' ', '').replace('+', '').replace('-', '')
    if p.startswith('0'):
        return '255' + p[1:]
    if p.startswith('255'):
        return p
    return '255' + p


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
        phone_raw = str(request.data.get("phone", "")).strip()
        invoice_id = request.data.get("invoice_id")

        if not phone_raw:
            return Response(
                {"detail": "Namba ya simu inahitajika."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        phone = normalize_phone(phone_raw)
        if len(phone) < 12:
            return Response(
                {"detail": "Namba ya simu si sahihi."},
                status=status.HTTP_400_BAD_REQUEST,
            )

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

        # Tengeneza PaymentTransaction (PENDING)
        tx = PaymentTransaction.objects.create(
            user=request.user,
            invoice=invoice_obj,
            provider=provider,
            phone=phone,              # ⬅️ MUHIMU: weka phone!
            reference=reference,
            amount=amount,
            currency="TZS",
            status="PENDING",
        )

        # ============ TUMIA OMB R KWA KEDESH MUSIC RELAY ============
        if provider == 'AZAMPAY':
            try:
                relay_secret = getattr(settings, 'AZAMPAY_RELAY_SECRET', '')
                relay_url = getattr(settings, 'KEDESH_RELAY_URL', KEDESH_RELAY_URL)

                payload = {
                    "accountNumber": phone,
                    "amount": str(int(amount)),
                    "externalId": reference,
                }
                headers = {
                    "Content-Type": "application/json",
                }
                if relay_secret:
                    headers["X-Relay-Secret"] = relay_secret

                logger.info(f"[INVOICE] Inatuma USSD kwa Kedesh Relay: {relay_url}, ref={reference}")

                res = requests.post(
                    relay_url,
                    json=payload,
                    headers=headers,
                    timeout=30,
                )
                logger.info(f"[INVOICE] Relay response: status={res.status_code}, body={res.text[:300]}")
                res.raise_for_status()
                relay_data = res.json()

                # Sasisha tx na azampay_ref kama ipo
                azam_ref = relay_data.get('azampay_ref') or relay_data.get('ref')
                if azam_ref:
                    tx.provider_reference = str(azam_ref)
                    tx.save(update_fields=['provider_reference'])

                return Response(
                    {
                        "reference": reference,
                        "plan": plan,
                        "phone": phone,
                        "invoice_id": str(invoice_obj.id) if invoice_obj else None,
                        "amount": str(amount),
                        "transaction": PaymentTransactionSerializer(tx).data,
                        "message": "USSD imetumwa kwenye simu yako. Thibitisha malipo.",
                        "provider": relay_data.get('provider'),
                        "relay_response": relay_data,
                    },
                    status=status.HTTP_201_CREATED,
                )
            except requests.exceptions.RequestException as e:
                logger.error(f"[INVOICE] Relay error: {str(e)}")
                tx.status = "FAILED"
                tx.save(update_fields=["status"])
                return Response(
                    {"detail": f"Imeshindwa kutuma USSD: {str(e)}"},
                    status=status.HTTP_502_BAD_GATEWAY,
                )
            except Exception as e:
                logger.error(f"[INVOICE] General error: {str(e)}")
                tx.status = "FAILED"
                tx.save(update_fields=["status"])
                return Response(
                    {"detail": f"Hitilafu: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        # LIPA_NAMBA — manual
        return Response(
            {
                "reference": reference,
                "plan": plan,
                "phone": phone,
                "invoice_id": str(invoice_obj.id) if invoice_obj else None,
                "amount": str(amount),
                "transaction": PaymentTransactionSerializer(tx).data,
                "message": "Lipia kwa: CRDB 015C000UN7L00 (Lwagaka Business Consultant)",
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

        reference = (
            request.data.get("reference")
            or request.data.get("utilityref")
            or request.data.get("externalId")
        )
        tx_status = str(
            request.data.get("status")
            or request.data.get("transactionstatus")
            or ""
        ).upper()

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