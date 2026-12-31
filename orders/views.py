from django.shortcuts import render

# Create your views here.
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from cart.views import _cart_items, _totals
from cart.models import CartItem
from products.models import Product
from .forms import CheckoutForm
from .models import Order, OrderItem


def checkout(request):
    items = _cart_items(request)
    if not items:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart')
    initial = {}
    if request.user.is_authenticated:
        profile = request.user.profile
        initial = {
            'full_name': request.user.get_full_name(),
            'email': request.user.email,
            'mobile': profile.mobile,
            'address': profile.address,
            'city': profile.city,
            'state': profile.state,
            'pin_code': profile.pin_code,
        }
    subtotal, delivery, total = _totals(items)
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    locked_items = []
                    for item in items:
                        product = Product.objects.select_for_update().get(pk=item['product'].pk)
                        if item['quantity'] > product.stock:
                            raise ValueError(f'{product.name} has insufficient stock.')
                        locked_items.append((product, item['quantity']))
                    data = form.cleaned_data
                    order = Order.objects.create(
                        user=request.user if request.user.is_authenticated else None,
                        full_name=data['full_name'], mobile=data['mobile'], email=data['email'],
                        address=data['address'], city=data['city'], state=data['state'], pin_code=data['pin_code'],
                        subtotal=subtotal, delivery_charge=delivery, total=total,
                        payment_method=data['payment_method'],
                    )
                    for product, quantity in locked_items:
                        product.stock -= quantity
                        product.save(update_fields=['stock'])
                        OrderItem.objects.create(
                            order=order, product=product, product_name=product.name,
                            price=product.selling_price, quantity=quantity,
                            line_total=product.selling_price * quantity,
                        )
                if request.user.is_authenticated:
                    CartItem.objects.filter(user=request.user).delete()
                else:
                    request.session['cart'] = {}
                    request.session.modified = True
                if order.email:
                    send_mail('Your Farm Fresh order', f'Thank you! Your order ID is {order.order_id}.',
                              None, [order.email], fail_silently=True)
                if order.payment_method == 'razorpay':
                    return redirect('payments:create', order_id=order.order_id)
                return redirect('orders:success', order_id=order.order_id)
            except ValueError as exc:
                messages.error(request, str(exc))
    else:
        form = CheckoutForm(initial=initial)
    return render(request, 'orders/checkout.html', {'form': form, 'items': items, 'subtotal': subtotal, 'delivery': delivery, 'total': total})


@login_required
def my_orders(request):
    return render(request, 'orders/my_orders.html', {'orders': Order.objects.filter(user=request.user)})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, 'orders/detail.html', {'order': order})


@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    if order.status not in ('pending', 'confirmed'):
        messages.error(request, 'This order can no longer be cancelled.')
    elif request.method == 'POST':
        with transaction.atomic():
            order = Order.objects.select_for_update().get(pk=order.pk)
            if order.status in ('pending', 'confirmed'):
                for item in order.items.select_related('product'):
                    item.product.stock += item.quantity
                    item.product.save(update_fields=['stock'])
                order.status = 'cancelled'
                order.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Order cancelled successfully.')
    return redirect('orders:detail', order_id=order.order_id)


def success(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    if request.user.is_authenticated and order.user and order.user != request.user:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    return render(request, 'orders/success.html', {'order': order})
