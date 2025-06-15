from rest_framework import serializers

from catalog.models import Product
from catalog.serializers import ProductSerializer

from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="product", write_only=True
    )
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ("id", "product", "product_id", "quantity", "unit_price", "line_total")
        read_only_fields = ("id", "unit_price", "line_total")

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value

    def validate(self, attrs):
        product = attrs.get("product") or getattr(self.instance, "product", None)
        quantity = attrs.get("quantity", getattr(self.instance, "quantity", 0))
        if product and quantity > product.stock:
            raise serializers.ValidationError("Requested quantity exceeds available stock.")
        return attrs

    def create(self, validated_data):
        cart = validated_data["cart"]
        product = validated_data["product"]
        quantity = validated_data["quantity"]
        existing = CartItem.objects.filter(cart=cart, product=product).first()
        new_quantity = quantity + (existing.quantity if existing else 0)
        if new_quantity > product.stock:
            raise serializers.ValidationError("Requested quantity exceeds available stock.")
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": quantity, "unit_price": product.price},
        )
        if not created:
            item.quantity += quantity
            item.unit_price = product.price
            item.save()
        return item

    def update(self, instance, validated_data):
        instance.quantity = validated_data.get("quantity", instance.quantity)
        instance.unit_price = instance.product.price
        instance.save()
        return instance


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ("id", "items", "total_amount")

    def get_total_amount(self, obj):
        return obj.total_amount()
