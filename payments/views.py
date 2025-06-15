from decimal import Decimal

import requests
import stripe
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order, OrderStatus, PaymentStatus as OrderPaymentStatus

from .models import Payment, PaymentProvider, PaymentStatus


def to_minor_units(amount: Decimal) -> int:
    return int((amount * Decimal("100")).quantize(Decimal("1")))


class StripePaymentIntentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get("order_id")
        order = get_object_or_404(Order, id=order_id)
        if order.user != request.user and not request.user.is_staff:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        if not settings.STRIPE_SECRET_KEY:
            return Response({"detail": "Stripe is not configured."}, status=status.HTTP_400_BAD_REQUEST)

        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            intent = stripe.PaymentIntent.create(
                amount=to_minor_units(order.total_amount),
                currency=order.currency.lower(),
                metadata={"order_id": str(order.id)},
            )
        except stripe.error.StripeError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        payment = Payment.objects.create(
            order=order,
            provider=PaymentProvider.STRIPE,
            amount=order.total_amount,
            currency=order.currency,
            provider_reference=intent.id,
            status=PaymentStatus.INITIALIZED,
            raw_response=intent,
        )
        return Response(
            {"client_secret": intent.client_secret, "payment_id": payment.id},
            status=status.HTTP_201_CREATED,
        )


class StripeWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
        if not settings.STRIPE_WEBHOOK_SECRET:
            return Response({"detail": "Stripe webhook not configured."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return Response({"detail": "Invalid payload."}, status=status.HTTP_400_BAD_REQUEST)
        except stripe.error.SignatureVerificationError:
            return Response({"detail": "Invalid signature."}, status=status.HTTP_400_BAD_REQUEST)

        if event["type"] == "payment_intent.succeeded":
            intent = event["data"]["object"]
            payment = Payment.objects.filter(
                provider=PaymentProvider.STRIPE, provider_reference=intent["id"]
            ).first()
            if payment:
                payment.status = PaymentStatus.PAID
                payment.raw_response = intent
                payment.save(update_fields=["status", "raw_response"])
                order = payment.order
                order.payment_status = OrderPaymentStatus.PAID
                order.status = OrderStatus.PAID
                order.save(update_fields=["payment_status", "status"])
        elif event["type"] == "payment_intent.payment_failed":
            intent = event["data"]["object"]
            payment = Payment.objects.filter(
                provider=PaymentProvider.STRIPE, provider_reference=intent["id"]
            ).first()
            if payment:
                payment.status = PaymentStatus.FAILED
                payment.raw_response = intent
                payment.save(update_fields=["status", "raw_response"])
                order = payment.order
                order.payment_status = OrderPaymentStatus.FAILED
                order.save(update_fields=["payment_status"])

        return Response({"status": "ok"})


class PayPalCreateOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get("order_id")
        order = get_object_or_404(Order, id=order_id)
        if order.user != request.user and not request.user.is_staff:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        if not settings.PAYPAL_CLIENT_ID or not settings.PAYPAL_SECRET:
            return Response({"detail": "PayPal is not configured."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token_response = requests.post(
                f"{settings.PAYPAL_BASE_URL}/v1/oauth2/token",
                auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_SECRET),
                data={"grant_type": "client_credentials"},
                timeout=20,
            )
            token_response.raise_for_status()
            access_token = token_response.json()["access_token"]
            order_response = requests.post(
                f"{settings.PAYPAL_BASE_URL}/v2/checkout/orders",
                headers={"Authorization": f"Bearer {access_token}"},
                json={
                    "intent": "CAPTURE",
                    "purchase_units": [
                        {
                            "amount": {
                                "currency_code": order.currency,
                                "value": str(order.total_amount),
                            }
                        }
                    ],
                },
                timeout=20,
            )
            order_response.raise_for_status()
            response_data = order_response.json()
        except requests.RequestException as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        payment = Payment.objects.create(
            order=order,
            provider=PaymentProvider.PAYPAL,
            amount=order.total_amount,
            currency=order.currency,
            provider_reference=response_data.get("id", ""),
            status=PaymentStatus.INITIALIZED,
            raw_response=response_data,
        )
        approve_url = next(
            (link["href"] for link in response_data.get("links", []) if link.get("rel") == "approve"),
            "",
        )
        return Response(
            {"paypal_order_id": response_data.get("id"), "approve_url": approve_url, "payment_id": payment.id},
            status=status.HTTP_201_CREATED,
        )


class PayPalCaptureOrderView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        paypal_order_id = request.data.get("paypal_order_id")
        payment = Payment.objects.filter(
            provider=PaymentProvider.PAYPAL, provider_reference=paypal_order_id
        ).select_related("order").first()
        if not payment:
            return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)
        order = payment.order
        if order.user != request.user and not request.user.is_staff:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        if not settings.PAYPAL_CLIENT_ID or not settings.PAYPAL_SECRET:
            return Response({"detail": "PayPal is not configured."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token_response = requests.post(
                f"{settings.PAYPAL_BASE_URL}/v1/oauth2/token",
                auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_SECRET),
                data={"grant_type": "client_credentials"},
                timeout=20,
            )
            token_response.raise_for_status()
            access_token = token_response.json()["access_token"]
            capture_response = requests.post(
                f"{settings.PAYPAL_BASE_URL}/v2/checkout/orders/{paypal_order_id}/capture",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=20,
            )
            capture_response.raise_for_status()
            response_data = capture_response.json()
        except requests.RequestException as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        payment.status = PaymentStatus.PAID
        payment.raw_response = response_data
        payment.save(update_fields=["status", "raw_response"])
        order.payment_status = OrderPaymentStatus.PAID
        order.status = OrderStatus.PAID
        order.save(update_fields=["payment_status", "status"])
        return Response({"detail": "Payment captured.", "status": response_data.get("status")})
