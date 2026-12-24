from django.conf import settings
from django.db import models
from django.utils import timezone


class Subscription(models.Model):
    PLAN_FREE = "FREE"
    PLAN_PRO = "PRO"
    PLAN_CHOICES = [
        (PLAN_FREE, "Free Trial"),
        (PLAN_PRO, "Pro Monthly"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subscription",
    )
    plan = models.CharField(max_length=16, choices=PLAN_CHOICES, default=PLAN_FREE)
    free_invoices_used = models.PositiveIntegerField(default=0)
    free_invoices_limit = models.PositiveIntegerField(default=2)
    active_until = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} - {self.plan}"

    @property
    def is_pro_active(self):
        return bool(
            self.plan == self.PLAN_PRO
            and self.active_until
            and self.active_until > timezone.now()
        )

    def can_create_invoice(self):
        if self.is_pro_active:
            return True
        return self.free_invoices_used < self.free_invoices_limit


class PaymentTransaction(models.Model):
    PLAN_SINGLE_DOC = "SINGLE_DOC"
    PLAN_PRO_MONTHLY = "PRO_MONTHLY"
    PLAN_CHOICES = [
        (PLAN_SINGLE_DOC, "Single Invoice (TZS 1,000)"),
        (PLAN_PRO_MONTHLY, "Pro Monthly (TZS 10,000)"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payment_transactions",
    )
    invoice = models.ForeignKey(
        "invoices.Invoice",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="payment_transactions",
    )
    plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default=PLAN_PRO_MONTHLY,
    )
    phone = models.CharField(max_length=32, blank=True)
    provider = models.CharField(max_length=32, default="AZAMPAY")
    reference = models.CharField(max_length=100, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="TZS")
    status = models.CharField(max_length=20, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reference} ({self.status})"