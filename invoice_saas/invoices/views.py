from django.db.models import F
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.template import TemplateDoesNotExist
from django.template.loader import render_to_string
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError):
    HTML = None
    WEASYPRINT_AVAILABLE = False

from billing.models import PaymentTransaction, Subscription
from .models import Client, CompanyProfile, Invoice
from .serializers import ClientSerializer, CompanyProfileSerializer, InvoiceSerializer

# Weka False ukisharidhika na majaribio ili kurudisha gate ya malipo ya AzamPay
BYPASS_BILLING_FOR_TESTING = True

TEMPLATE_MAP = {
    "emerald": "invoices/invoice_pdf.html",
    "corporate": "invoices/invoice_pdf_corporate.html",
    "minimal": "invoices/invoice_pdf_minimal.html",
    "royal_gold": "invoices/invoice_pdf_royal_gold.html",
    "sunset_coral": "invoices/invoice_pdf_sunset_coral.html",
    "ocean_teal": "invoices/invoice_pdf_ocean_teal.html",
    "crimson_bold": "invoices/invoice_pdf_crimson_bold.html",
    "forest_botanical": "invoices/invoice_pdf_forest_botanical.html",
    "indigo_saas": "invoices/invoice_pdf_indigo_saas.html",
    "monochrome_pro": "invoices/invoice_pdf_monochrome_pro.html",
}

SINGLE_DOC_PRICE_TZS = 1000
PRO_MONTHLY_PRICE_TZS = 10000


def _is_invoice_export_authorized(user, invoice: Invoice) -> tuple[bool, Subscription]:
    sub, _ = Subscription.objects.get_or_create(user=user)
    if BYPASS_BILLING_FOR_TESTING:
        return True, sub
    if sub.is_pro_active:
        return True, sub
    paid_single_doc = PaymentTransaction.objects.filter(
        user=user,
        invoice=invoice,
        status="PAID",
    ).exists()
    return paid_single_doc, sub


class CompanyProfileAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile, _ = CompanyProfile.objects.get_or_create(
            user=request.user,
            defaults={"company_name": request.user.get_full_name() or request.user.username},
        )
        return Response(CompanyProfileSerializer(profile, context={"request": request}).data)

    def put(self, request):
        profile, _ = CompanyProfile.objects.get_or_create(
            user=request.user,
            defaults={"company_name": request.user.get_full_name() or request.user.username},
        )
        serializer = CompanyProfileSerializer(
            profile, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ClientListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ClientSerializer

    def get_queryset(self):
        return Client.objects.filter(user=self.request.user).order_by("name")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class InvoiceListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = InvoiceSerializer

    def get_queryset(self):
        return (
            Invoice.objects.filter(user=self.request.user)
            .select_related("client", "company")
            .prefetch_related("items")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        if not CompanyProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError({"company": "Weka kwanza wasifu wa kampuni (CompanyProfile)."})
        sub, _ = Subscription.objects.get_or_create(user=self.request.user)
        if not BYPASS_BILLING_FOR_TESTING and not sub.can_create_invoice():
            raise PermissionDenied("Umemaliza invoice za bure. Lipia Pro kupitia AzamPay.")
        invoice = serializer.save()
        if not sub.is_pro_active:
            Subscription.objects.filter(pk=sub.pk).update(
                free_invoices_used=F("free_invoices_used") + 1
            )
        return invoice


class InvoiceSignatureAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, invoice_id):
        invoice = get_object_or_404(Invoice, id=invoice_id, user=request.user)
        file_obj = request.FILES.get("signature")
        if not file_obj:
            return Response(
                {"detail": "Tuma faili la sahihi (signature)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        signer_name = (request.data.get("signer_name") or "").strip()
        invoice.signature = file_obj
        if signer_name:
            invoice.signer_name = signer_name
        invoice.signed_at = timezone.now()
        invoice.save(update_fields=["signature", "signer_name", "signed_at"])

        return Response(
            InvoiceSerializer(invoice, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )


class InvoicePDFDownloadAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, invoice_id):
        invoice = get_object_or_404(
            Invoice.objects.select_related("company", "client").prefetch_related("items"),
            id=invoice_id,
            user=request.user,
        )

        export_mode = (request.query_params.get("mode") or "").strip().lower()
        is_print = export_mode == "print" or request.query_params.get("print") == "1"

        authorized, _sub = _is_invoice_export_authorized(request.user, invoice)

        # Mlango wa malipo kabla ya kudownload au kuprint PDF
        if not BYPASS_BILLING_FOR_TESTING and not authorized:
            return Response(
                {
                    "detail": "Lipia TZS 1,000 kwa invoice hii au TZS 10,000 kwa mwezi mzima (unlimited) ili kudownload au kuprint.",
                    "payment_required": True,
                    "requested_action": "print" if is_print else "download",
                    "invoice_id": str(invoice.id),
                    "invoice_number": invoice.invoice_number,
                    "currency": "TZS",
                    "single_doc_amount": SINGLE_DOC_PRICE_TZS,
                    "pro_monthly_amount": PRO_MONTHLY_PRICE_TZS,
                    "amount": SINGLE_DOC_PRICE_TZS,
                    "checkout_endpoint": "/api/billing/checkout/",
                },
                status=status.HTTP_402_PAYMENT_REQUIRED,
            )

        show_watermark = False
        active_signature = invoice.signature or invoice.company.signature

        template_name = TEMPLATE_MAP.get(invoice.template_style, "invoices/invoice_pdf.html")
        context = {
            "invoice": invoice,
            "company": invoice.company,
            "client": invoice.client,
            "active_signature": active_signature,
            "show_watermark": show_watermark,
            "template_style": invoice.template_style,
        }
        try:
            html_string = render_to_string(template_name, context)
        except TemplateDoesNotExist:
            html_string = render_to_string("invoices/invoice_pdf.html", context)

        if not WEASYPRINT_AVAILABLE:
            return Response(
                {
                    "detail": "WeasyPrint GTK/Pango runtime haipo kwenye mazingira haya.",
                    "invoice_number": invoice.invoice_number,
                    "template_style": invoice.template_style,
                    "signed_at": invoice.signed_at,
                    "total": str(invoice.total),
                    "show_watermark": show_watermark,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        pdf_bytes = HTML(string=html_string, base_url=request.build_absolute_uri("/")).write_pdf()
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        disposition = "inline" if is_print else "attachment"
        response["Content-Disposition"] = f'{disposition}; filename="{invoice.invoice_number}.pdf"'
        return response