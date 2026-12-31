from django.shortcuts import render

# Create your views here.
import hmac
import hashlib
from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from orders.models import Order
from .models import Payment


def create_payment(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    if request.user.is_authenticated and order.user and order.user != request.user:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    payment, created = Payment.objects.get_or_create(order=order, defaults={'amount': order.total})
    if payment.status == 'paid':
        return redirect('orders:success', order_id=order.order_id)
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        messages.error(request, 'Razorpay is not configured. Please choose Cash on Delivery.')
        return redirect('orders:detail', order_id=order.order_id) if request.user.is_authenticated else redirect('orders:success', order_id=order.order_id)
    try:
        import razorpay
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        razorpay_order = client.order.create({
            'amount': int(order.total * 100),
            'currency': 'INR',
            'receipt': str(order.order_id),
            'payment_capture': 1,
        })
        payment.razorpay_order_id = razorpay_order['id']
        payment.status = 'created'
        payment.save(update_fields=['razorpay_order_id', 'status', 'updated_at'])
    except Exception as exc:
        messages.error(request, f'Unable to create Razorpay order: {exc}')
        payment.status = 'failed'
        payment.save(update_fields=['status', 'updated_at'])
        return redirect('orders:success', order_id=order.order_id)
    return render(request, 'payments/checkout.html', {
        'order': order, 'payment': payment,
        'key_id': settings.RAZORPAY_KEY_ID,
        'razorpay_amount': int(order.total * 100),
    })


@require_POST
def verify_payment(request):
    razorpay_order_id = request.POST.get('razorpay_order_id', '')
    razorpay_payment_id = request.POST.get('razorpay_payment_id', '')
    razorpay_signature = request.POST.get('razorpay_signature', '')
    payment = get_object_or_404(Payment, razorpay_order_id=razorpay_order_id)
    if payment.status == 'paid':
        return redirect('orders:success', order_id=payment.order.order_id)
    message = f'{razorpay_order_id}|{razorpay_payment_id}'
    expected = hmac.new(
        settings.RAZORPAY_KEY_SECRET.encode(),
        message.encode(),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(expected, razorpay_signature):
        payment.status = 'failed'
        payment.save(update_fields=['status', 'updated_at'])
        messages.error(request, 'Payment verification failed.')
        return redirect('orders:success', order_id=payment.order.order_id)
    payment.razorpay_payment_id = razorpay_payment_id
    payment.razorpay_signature = razorpay_signature
    payment.status = 'paid'
    payment.save(update_fields=['razorpay_payment_id', 'razorpay_signature', 'status', 'updated_at'])
    if payment.order.status == 'pending':
        payment.order.status = 'confirmed'
        payment.order.save(update_fields=['status', 'updated_at'])
    messages.success(request, 'Payment verified successfully.')
    return redirect('orders:success', order_id=payment.order.order_id)
