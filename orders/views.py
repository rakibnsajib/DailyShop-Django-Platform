from decimal import Decimal

from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from cart.services import get_or_create_cart

from .models import Order, OrderItem, OrderStatus, PaymentStatus
from .serializers import CheckoutSerializer, OrderSerializer, OrderStatusSerializer


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Order.objects.prefetch_related("items__product")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(user=self.request.user)

    @action(detail=False, methods=["post"])
    def checkout(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = get_or_create_cart(request.user)
        with transaction.atomic():
            cart_items = cart.items.select_related("product").select_for_update()
            if not cart_items.exists():
                return Response({"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)
            total_amount = sum((item.line_total for item in cart_items), Decimal("0.00"))
            for item in cart_items:
                if item.quantity > item.product.stock:
                    return Response(
                        {"detail": f"{item.product.name} does not have enough stock."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
            order = Order.objects.create(
                user=request.user,
                total_amount=total_amount,
                currency="USD",
                shipping_name=serializer.validated_data["shipping_name"],
                shipping_line1=serializer.validated_data["shipping_line1"],
                shipping_line2=serializer.validated_data.get("shipping_line2", ""),
                shipping_city=serializer.validated_data["shipping_city"],
                shipping_state=serializer.validated_data.get("shipping_state", ""),
                shipping_postal_code=serializer.validated_data["shipping_postal_code"],
                shipping_country=serializer.validated_data["shipping_country"],
                status=OrderStatus.PENDING,
                payment_status=PaymentStatus.UNPAID,
            )
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    unit_price=item.product.price,
                )
                item.product.stock -= item.quantity
                item.product.save(update_fields=["stock"])
            cart_items.delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["patch"], permission_classes=[permissions.IsAdminUser])
    def status(self, request, pk=None):
        order = self.get_object()
        serializer = OrderStatusSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
