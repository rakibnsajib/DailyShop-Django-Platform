from decimal import Decimal

from django.contrib import messages
import re

from django.contrib.auth import authenticate, get_user_model, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from django.db.models import Prefetch

from catalog.models import Category, Product
from orders.models import Order, OrderItem, OrderStatus, PaymentStatus

from .forms import CheckoutForm, LoginForm, RegisterForm


def _get_cart(session):
    return session.setdefault("web_cart", {})


def _get_wishlist(session):
    return session.setdefault("web_wishlist", [])


def _cart_items(cart_data):
    product_ids = [int(pid) for pid in cart_data.keys()]
    products = Product.objects.filter(id__in=product_ids, is_active=True).select_related("category")
    product_map = {product.id: product for product in products}
    items = []
    total = Decimal("0.00")
    for product_id, quantity in cart_data.items():
        product = product_map.get(int(product_id))
        if not product:
            continue
        line_total = product.price * quantity
        total += line_total
        items.append(
            {
                "product": product,
                "quantity": quantity,
                "line_total": line_total,
            }
        )
    return items, total


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest" or "application/json" in request.headers.get(
        "accept", ""
    )


def _cart_payload(request):
    cart_data = _get_cart(request.session)
    items, total = _cart_items(cart_data)
    payload_items = []
    for item in items:
        product = item["product"]
        payload_items.append(
            {
                "id": product.id,
                "slug": product.slug,
                "quantity": item["quantity"],
                "line_total": str(item["line_total"]),
                "price": str(product.price),
            }
        )
    cart_count = sum(cart_data.values()) if isinstance(cart_data, dict) else 0
    return {"items": payload_items, "total": str(total), "cart_count": cart_count}


def _wishlist_payload(request, product_id=None):
    wishlist_ids = _get_wishlist(request.session)
    wishlist_count = len(wishlist_ids)
    in_wishlist = product_id in wishlist_ids if product_id is not None else None
    return {"wishlist_count": wishlist_count, "in_wishlist": in_wishlist}


def _get_checkout_user(request):
    if request.user.is_authenticated:
        return request.user
    User = get_user_model()
    user = User.objects.filter(email="guest@ecommerce.local").first()
    if user:
        return user
    base_username = "guest"
    username = base_username
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base_username}-{counter}"
        counter += 1
    user = User.objects.create_user(
        username=username,
        email="guest@ecommerce.local",
        password=User.objects.make_random_password(),
    )
    return user


def _safe_next_url(request, next_url):
    if next_url and not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return ""
    return next_url or ""


def _build_username(email):
    base = email.split("@")[0].lower()
    base = re.sub(r"[^a-z0-9_.-]+", "", base).strip(".-_")
    if not base:
        base = "user"
    User = get_user_model()
    username = base
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1
    return username


def home(request):
    categories = (
        Category.objects.filter(is_active=True)
        .order_by("name")
        .prefetch_related(
            Prefetch(
                "products",
                queryset=Product.objects.filter(is_active=True)
                .select_related("category")
                .order_by("-updated_at"),
            )
        )
    )
    featured_products = (
        Product.objects.filter(is_active=True, stock__gt=0)
        .select_related("category")
        .order_by("-updated_at")[:8]
    )
    wishlist_ids = set(_get_wishlist(request.session))
    context = {
        "categories": categories,
        "featured_products": featured_products,
        "wishlist_ids": wishlist_ids,
    }
    return render(request, "web/home.html", context)


def login_view(request):
    if request.user.is_authenticated:
        return redirect("web:profile")

    next_url = _safe_next_url(request, request.GET.get("next") or request.POST.get("next", ""))
    form = LoginForm()

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].lower().strip()
            password = form.cleaned_data["password"]
            user = authenticate(request, email=email, password=password)
            if user:
                auth_login(request, user)
                return redirect(next_url or "web:home")
            form.add_error(None, "Invalid email or password.")

    return render(
        request,
        "web/auth.html",
        {"mode": "login", "form": form, "next_url": next_url},
    )


def register_view(request):
    if request.user.is_authenticated:
        return redirect("web:profile")

    next_url = _safe_next_url(request, request.GET.get("next") or request.POST.get("next", ""))
    form = RegisterForm()

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password1"]
            full_name = form.cleaned_data["full_name"].strip()
            name_parts = full_name.split()
            first_name = name_parts[0] if name_parts else ""
            last_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else ""
            user = get_user_model().objects.create_user(
                username=_build_username(email),
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )
            auth_login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect(next_url or "web:home")

    return render(
        request,
        "web/auth.html",
        {"mode": "register", "form": form, "next_url": next_url},
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    related_products = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(id=product.id)
        .order_by("-updated_at")[:4]
    )
    wishlist_ids = set(_get_wishlist(request.session))
    return render(
        request,
        "web/product_detail.html",
        {"product": product, "related_products": related_products, "wishlist_ids": wishlist_ids},
    )


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = (
        category.products.filter(is_active=True)
        .select_related("category")
        .order_by("-updated_at")
    )
    wishlist_ids = set(_get_wishlist(request.session))
    return render(
        request,
        "web/category_detail.html",
        {"category": category, "products": products, "wishlist_ids": wishlist_ids},
    )


def cart_detail(request):
    cart_data = _get_cart(request.session)
    items, total = _cart_items(cart_data)
    return render(request, "web/cart.html", {"items": items, "total": total})


@require_POST
def cart_add(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    if product.stock < 1:
        if _is_ajax(request):
            return JsonResponse({"detail": "This product is out of stock."}, status=400)
        messages.error(request, "This product is out of stock.")
        return redirect("web:product-detail", slug=slug)
    cart_data = _get_cart(request.session)
    quantity = int(request.POST.get("quantity", 1))
    quantity = max(1, quantity)
    current = cart_data.get(str(product.id), 0)
    new_quantity = min(current + quantity, product.stock)
    cart_data[str(product.id)] = new_quantity
    request.session.modified = True
    if _is_ajax(request):
        return JsonResponse({"ok": True, "cart": _cart_payload(request)})
    messages.success(request, f"{product.name} added to cart.")
    return redirect("web:cart")


@require_POST
def cart_update(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    cart_data = _get_cart(request.session)
    next_url = request.POST.get("next")
    if next_url and not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_url = None
    if product.stock < 1:
        cart_data.pop(str(product.id), None)
        request.session.modified = True
        if _is_ajax(request):
            return JsonResponse({"detail": "This product is out of stock."}, status=400)
        messages.error(request, "This product is out of stock.")
        return redirect(next_url or "web:cart")
    quantity = int(request.POST.get("quantity", 1))
    quantity = max(1, quantity)
    cart_data[str(product.id)] = min(quantity, product.stock)
    request.session.modified = True
    if _is_ajax(request):
        return JsonResponse({"ok": True, "cart": _cart_payload(request)})
    messages.success(request, "Cart updated.")
    return redirect(next_url or "web:cart")


@require_POST
def cart_remove(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    cart_data = _get_cart(request.session)
    cart_data.pop(str(product.id), None)
    request.session.modified = True
    if _is_ajax(request):
        return JsonResponse({"ok": True, "cart": _cart_payload(request)})
    messages.info(request, f"{product.name} removed from cart.")
    return redirect("web:cart")


def wishlist_detail(request):
    wishlist_ids = _get_wishlist(request.session)
    products = Product.objects.filter(id__in=wishlist_ids, is_active=True).select_related("category")
    ordered_products = sorted(products, key=lambda item: wishlist_ids.index(item.id))
    return render(
        request,
        "web/wishlist.html",
        {"products": ordered_products, "wishlist_ids": set(wishlist_ids)},
    )


@require_POST
def wishlist_toggle(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    wishlist_ids = _get_wishlist(request.session)
    if product.id in wishlist_ids:
        wishlist_ids.remove(product.id)
        in_wishlist = False
    else:
        wishlist_ids.append(product.id)
        in_wishlist = True
    request.session.modified = True
    if _is_ajax(request):
        payload = _wishlist_payload(request, product_id=product.id)
        payload["in_wishlist"] = in_wishlist
        payload["product_id"] = product.id
        return JsonResponse({"ok": True, "wishlist": payload})
    return redirect("web:wishlist")


def checkout(request):
    cart_data = _get_cart(request.session)
    items, total = _cart_items(cart_data)
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("web:cart")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            product_ids = [item["product"].id for item in items]
            with transaction.atomic():
                products = (
                    Product.objects.select_for_update()
                    .filter(id__in=product_ids, is_active=True)
                    .select_related("category")
                )
                product_map = {product.id: product for product in products}
                for product_id, quantity in cart_data.items():
                    product = product_map.get(int(product_id))
                    if not product or quantity > product.stock:
                        messages.error(
                            request,
                            "Stock changed. Please review your cart and try again.",
                        )
                        return redirect("web:cart")

                order = Order.objects.create(
                    user=_get_checkout_user(request),
                    status=OrderStatus.PENDING,
                    payment_status=PaymentStatus.UNPAID,
                    total_amount=total,
                    currency="USD",
                    shipping_name=form.cleaned_data["shipping_name"],
                    shipping_phone=form.cleaned_data.get("shipping_phone", ""),
                    shipping_line1=form.cleaned_data["shipping_line1"],
                    shipping_line2=form.cleaned_data.get("shipping_line2", ""),
                    shipping_city=form.cleaned_data["shipping_city"],
                    shipping_state=form.cleaned_data.get("shipping_state", ""),
                    shipping_postal_code=form.cleaned_data["shipping_postal_code"],
                    shipping_country=form.cleaned_data["shipping_country"],
                    notes=form.cleaned_data.get("notes", ""),
                )
                for product_id, quantity in cart_data.items():
                    product = product_map[int(product_id)]
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        unit_price=product.price,
                    )
                    product.stock -= quantity
                    product.save(update_fields=["stock"])

            request.session["web_cart"] = {}
            request.session.modified = True
            messages.success(request, "Order placed successfully.")
            return redirect("web:order-confirmation", order_id=order.id)
    else:
        form = CheckoutForm()

    return render(
        request,
        "web/checkout.html",
        {"items": items, "total": total, "form": form, "suppress_messages": True},
    )


def order_confirmation(request, order_id):
    order = (
        Order.objects.prefetch_related("items__product", "items__product__category")
        .select_related("user")
        .filter(id=order_id)
        .first()
    )
    if not order:
        messages.error(request, "Order not found.")
        return redirect("web:home")
    return render(request, "web/confirmation.html", {"order": order})


@login_required
def profile(request):
    return render(request, "web/profile.html", {"user_profile": request.user})


@login_required
def order_history(request):
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items__product")
        .order_by("-created_at")
    )
    return render(request, "web/orders.html", {"orders": orders})


@login_required
def logout_view(request):
    auth_logout(request)
    return redirect("web:home")


def terms(request):
    return render(request, "web/terms.html")


def returns(request):
    return render(request, "web/returns.html")


def privacy(request):
    return render(request, "web/privacy.html")


def shipping(request):
    return render(request, "web/shipping.html")
