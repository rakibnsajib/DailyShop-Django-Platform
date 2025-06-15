def cart_summary(request):
    cart_data = request.session.get("web_cart", {})
    count = sum(cart_data.values()) if isinstance(cart_data, dict) else 0
    return {"cart_count": count}
