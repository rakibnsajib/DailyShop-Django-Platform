from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CartClearView, CartDetailView, CartItemViewSet

router = DefaultRouter()
router.register("items", CartItemViewSet, basename="cart-items")

urlpatterns = [
    path("", CartDetailView.as_view(), name="cart-detail"),
    path("clear/", CartClearView.as_view(), name="cart-clear"),
    path("", include(router.urls)),
]
