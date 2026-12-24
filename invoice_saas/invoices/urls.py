from django.urls import path
from .views import (
    ClientListCreateAPIView,
    CompanyProfileAPIView,
    InvoiceListCreateAPIView,
    InvoicePDFDownloadAPIView,
    InvoiceSignatureAPIView,
)

urlpatterns = [
    path("company/", CompanyProfileAPIView.as_view(), name="company-profile"),
    path("clients/", ClientListCreateAPIView.as_view(), name="client-list"),
    path("", InvoiceListCreateAPIView.as_view(), name="invoice-list"),
    path("<uuid:invoice_id>/signature/", InvoiceSignatureAPIView.as_view(), name="invoice-signature"),
    path("<uuid:invoice_id>/pdf/", InvoicePDFDownloadAPIView.as_view(), name="invoice-pdf"),
]