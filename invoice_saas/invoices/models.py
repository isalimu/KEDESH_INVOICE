import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models, transaction
from django.utils import timezone


TEMPLATE_CHOICES = [
    ("emerald", "FinTech Emerald"),
    ("corporate", "Navy Corporate"),
    ("minimal", "Clean Minimal"),
    ("royal_gold", "Royal Gold Luxury"),
    ("sunset_coral", "Coral Creative"),
    ("ocean_teal", "Ocean Teal"),
    ("crimson_bold", "Crimson Executive"),
    ("forest_botanical", "Botanical Sage"),
    ("indigo_saas", "Indigo Cloud"),
    ("monochrome_pro", "Monochrome Ledger"),
]


class CompanyProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="company_profile",
    )
    company_name = models.CharField(max_length=200)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    tin_number = models.CharField(max_length=50, blank=True)
    payment_details = models.TextField(blank=True)
    default_template = models.CharField(
        max_length=24, choices=TEMPLATE_CHOICES, default="emerald"
    )
    logo = models.ImageField(upload_to="companies/logos/", blank=True, null=True)
    stamp = models.ImageField(upload_to="companies/stamps/", blank=True, null=True)
    signature = models.ImageField(upload_to="companies/signatures/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


class Client(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="clients",
    )
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Invoice(models.Model):
    STATUS_CHOICES = [
        ("UNPAID", "Unpaid"),
        ("PAID", "Paid"),
        ("CANCELLED", "Cancelled"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="invoices",
    )
    company = models.ForeignKey(
        CompanyProfile,
        on_delete=models.PROTECT,
        related_name="invoices",
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="invoices",
    )

    invoice_number = models.CharField(max_length=50, unique=True, blank=True)
    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(null=True, blank=True)
    currency = models.CharField(max_length=10, default="TZS")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    template_style = models.CharField(
        max_length=24, choices=TEMPLATE_CHOICES, default="emerald"
    )
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="UNPAID")

    # Sahihi ya mkononi (simu / tablet) maalum kwa invoice hii
    signature = models.ImageField(upload_to="invoices/signatures/", blank=True, null=True)
    signer_name = models.CharField(max_length=160, blank=True)
    signed_at = models.DateTimeField(null=True, blank=True)

    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_number or str(self.id)

    def save(self, *args, **kwargs):
        if not self.template_style and self.company_id:
            self.template_style = self.company.default_template
        if not self.invoice_number:
            prefix = "".join(ch for ch in self.company.company_name.upper() if ch.isalnum())[:3] or "INV"
            period = timezone.localdate().strftime("%Y%m")
            with transaction.atomic():
                count = (
                    Invoice.objects.select_for_update()
                    .filter(company=self.company, invoice_number__startswith=f"{prefix}-{period}-")
                    .count()
                    + 1
                )
                self.invoice_number = f"{prefix}-{period}-{count:04d}"
        super().save(*args, **kwargs)

    def recalculate_totals(self):
        items = self.items.all()
        subtotal = sum((item.line_total for item in items), Decimal("0.00"))
        tax_amount = (subtotal * self.tax_rate) / Decimal("100.00")
        self.subtotal = subtotal.quantize(Decimal("0.01"))
        self.tax_amount = tax_amount.quantize(Decimal("0.01"))
        self.total = (self.subtotal + self.tax_amount).quantize(Decimal("0.01"))
        self.save(update_fields=["subtotal", "tax_amount", "total"])


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    description = models.CharField(max_length=255)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)

    @property
    def line_total(self):
        return (self.quantity * self.unit_price).quantize(Decimal("0.01"))