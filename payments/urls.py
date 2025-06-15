from django.urls import path

from .views import (
    PayPalCaptureOrderView,
    PayPalCreateOrderView,
    StripePaymentIntentView,
    StripeWebhookView,
)

urlpatterns = [
    path("stripe/intent/", StripePaymentIntentView.as_view(), name="stripe-intent"),
    path("stripe/webhook/", StripeWebhookView.as_view(), name="stripe-webhook"),
    path("paypal/order/", PayPalCreateOrderView.as_view(), name="paypal-order"),
    path("paypal/capture/", PayPalCaptureOrderView.as_view(), name="paypal-capture"),
]
