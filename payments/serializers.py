from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ("id", "order", "provider", "status", "amount", "currency", "provider_reference")
        read_only_fields = ("id", "status", "provider_reference")
