def cart(request):
    count = 0
    if request.user.is_authenticated:
        from cart.models import CartItem
        count = sum(CartItem.objects.filter(user=request.user).values_list('quantity', flat=True))
    else:
        count = sum(request.session.get('cart', {}).values())
    return {'cart_count': count, 'whatsapp_phone': __import__('django.conf').conf.settings.WHATSAPP_PHONE}
