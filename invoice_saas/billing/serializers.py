from rest_framework import serializers
from .models import PaymentTransaction, Subscription


class SubscriptionSerializer(serializers.ModelSerializer):
    is_pro_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Subscription
        fields = ("plan", "free_invoices_used", "free_invoices_limit", "active_until", "is_pro_active")


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ("id", "provider", "reference", "amount", "currency", "status", "created_at")
        read_only_fields = ("id", "status", "created_at")