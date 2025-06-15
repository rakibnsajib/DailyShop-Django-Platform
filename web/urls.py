from django.urls import path

from .views import (
    cart_add,
    cart_detail,
    cart_remove,
    cart_update,
    checkout,
    category_detail,
    home,
    login_view,
    order_confirmation,
    order_history,
    profile,
    product_detail,
    register_view,
    logout_view,
    wishlist_detail,
    wishlist_toggle,
    privacy,
    returns,
    shipping,
    terms,
)

app_name = "web"

urlpatterns = [
    path("", home, name="home"),
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("categories/<slug:slug>/", category_detail, name="category-detail"),
    path("products/<slug:slug>/", product_detail, name="product-detail"),
    path("cart/", cart_detail, name="cart"),
    path("cart/add/<slug:slug>/", cart_add, name="cart-add"),
    path("cart/update/<slug:slug>/", cart_update, name="cart-update"),
    path("cart/remove/<slug:slug>/", cart_remove, name="cart-remove"),
    path("checkout/", checkout, name="checkout"),
    path("checkout/thank-you/<int:order_id>/", order_confirmation, name="order-confirmation"),
    path("account/", profile, name="profile"),
    path("account/orders/", order_history, name="order-history"),
    path("logout/", logout_view, name="logout"),
    path("wishlist/", wishlist_detail, name="wishlist"),
    path("wishlist/toggle/<slug:slug>/", wishlist_toggle, name="wishlist-toggle"),
    path("terms/", terms, name="terms"),
    path("returns/", returns, name="returns"),
    path("privacy/", privacy, name="privacy"),
    path("shipping/", shipping, name="shipping"),
]
