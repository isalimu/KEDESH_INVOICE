from django.db import transaction
from rest_framework import serializers
from .models import Client, CompanyProfile, Invoice, InvoiceItem


class CompanyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyProfile
        fields = (
            "id",
            "company_name",
            "address",
            "phone",
            "email",
            "tin_number",
            "payment_details",
            "default_template",
            "logo",
            "stamp",
            "signature",
            "created_at",
        )
        read_only_fields = ("id", "created_at")


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ("id", "name", "phone", "email", "address")
        read_only_fields = ("id",)


class InvoiceItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = InvoiceItem
        fields = ("id", "description", "quantity", "unit_price", "line_total")
        read_only_fields = ("id", "line_total")


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True)
    company_detail = CompanyProfileSerializer(source="company", read_only=True)
    client_detail = ClientSerializer(source="client", read_only=True)
    client_name = serializers.CharField(source="client.name", read_only=True)
    signature_url = serializers.SerializerMethodField()

    class Meta:
        model = Invoice
        fields = (
            "id",
            "company",
            "company_detail",
            "client",
            "client_detail",
            "client_name",
            "invoice_number",
            "issue_date",
            "due_date",
            "currency",
            "tax_rate",
            "template_style",
            "notes",
            "status",
            "signature",
            "signature_url",
            "signer_name",
            "signed_at",
            "subtotal",
            "tax_amount",
            "total",
            "items",
            "created_at",
        )
        read_only_fields = (
            "id",
            "company",
            "company_detail",
            "client_detail",
            "invoice_number",
            "signature_url",
            "signed_at",
            "subtotal",
            "tax_amount",
            "total",
            "created_at",
        )

    def get_signature_url(self, obj):
        if not obj.signature:
            return None
        request = self.context.get("request")
        url = obj.signature.url
        return request.build_absolute_uri(url) if request else url

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        if not items_data:
            raise serializers.ValidationError({"items": "Ongeza angalau bidhaa au huduma moja."})

        user = self.context["request"].user
        company = CompanyProfile.objects.filter(user=user).first()
        if not company:
            raise serializers.ValidationError({"company": "Weka kwanza wasifu wa kampuni."})

        if "template_style" not in validated_data or not validated_data["template_style"]:
            validated_data["template_style"] = company.default_template

        with transaction.atomic():
            invoice = Invoice.objects.create(user=user, company=company, **validated_data)
            InvoiceItem.objects.bulk_create(
                [InvoiceItem(invoice=invoice, **item) for item in items_data]
            )
            invoice.recalculate_totals()
        return invoice