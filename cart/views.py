from django.shortcuts import render

# Create your views here.
from decimal import Decimal
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from products.models import Product
from .models import CartItem


def _session_cart(request):
    return request.session.setdefault('cart', {})


def _cart_items(request):
    if request.user.is_authenticated:
        items = []
        for item in CartItem.objects.select_related('product').filter(user=request.user):
            items.append({'product': item.product, 'quantity': item.quantity, 'db_item': item, 'line_total': item.product.selling_price * item.quantity})
        return items
    items = []
    for pk, quantity in _session_cart(request).items():
        product = get_object_or_404(Product, pk=pk, status='active')
        quantity = int(quantity)
        items.append({'product': product, 'quantity': quantity, 'db_item': None, 'line_total': product.selling_price * quantity})
    return items


def _totals(items):
    subtotal = sum((item['product'].selling_price * item['quantity'] for item in items), Decimal('0'))
    delivery = Decimal('50.00') if subtotal and subtotal < Decimal('500') else Decimal('0')
    return subtotal, delivery, subtotal + delivery


def cart(request):
    items = _cart_items(request)
    subtotal, delivery, total = _totals(items)
    count = sum(item['quantity'] for item in items)
    return render(request, 'cart/cart.html', {'items': items, 'subtotal': subtotal, 'delivery': delivery, 'total': total, 'count': count})


def add(request, slug):
    product = get_object_or_404(Product, slug=slug, status='active')
    quantity = int(request.POST.get('quantity', 1)) if request.method == 'POST' else 1
    quantity = max(1, quantity)
    if quantity > product.stock:
        messages.error(request, 'Requested quantity exceeds available stock.')
        return redirect(product.get_absolute_url())
    if request.user.is_authenticated:
        item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        new_quantity = quantity if created else item.quantity + quantity
        if new_quantity > product.stock:
            messages.error(request, 'Cart quantity exceeds available stock.')
        else:
            item.quantity = new_quantity
            item.save(update_fields=['quantity', 'updated_at'])
            messages.success(request, f'{product.name} added to cart.')
    else:
        cart = _session_cart(request)
        new_quantity = int(cart.get(str(product.pk), 0)) + quantity
        if new_quantity > product.stock:
            messages.error(request, 'Cart quantity exceeds available stock.')
        else:
            cart[str(product.pk)] = new_quantity
            request.session.modified = True
            messages.success(request, f'{product.name} added to cart.')
    return redirect('cart:cart')


def update(request, product_id):
    quantity = int(request.POST.get('quantity', 1))
    quantity = max(1, quantity)
    if request.user.is_authenticated:
        item = get_object_or_404(CartItem, user=request.user, product_id=product_id)
        if quantity > item.product.stock:
            messages.error(request, 'Requested quantity exceeds available stock.')
        else:
            item.quantity = quantity
            item.save(update_fields=['quantity', 'updated_at'])
    else:
        cart = _session_cart(request)
        product = get_object_or_404(Product, pk=product_id, status='active')
        if quantity > product.stock:
            messages.error(request, 'Requested quantity exceeds available stock.')
        else:
            cart[str(product_id)] = quantity
            request.session.modified = True
    return redirect('cart:cart')


def remove(request, product_id):
    if request.user.is_authenticated:
        CartItem.objects.filter(user=request.user, product_id=product_id).delete()
    else:
        cart = _session_cart(request)
        cart.pop(str(product_id), None)
        request.session.modified = True
    return redirect('cart:cart')


def buy_now(request, slug):
    add(request, slug)
    return redirect('orders:checkout')
