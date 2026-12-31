from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from products.models import Product, Category
from orders.models import Order
from payments.models import Payment


staff_required = user_passes_test(lambda u: u.is_active and u.is_staff, login_url='accounts:login')


@staff_required
def dashboard(request):
    stats = {
        'products': Product.objects.count(),
        'customers': User.objects.filter(is_staff=False).count(),
        'orders': Order.objects.count(),
        'revenue': Order.objects.filter(status='delivered').aggregate(total=Sum('total'))['total'] or 0,
        'pending': Order.objects.filter(status='pending').count(),
        'low_stock': Product.objects.filter(stock__lte=10).count(),
    }
    return render(request, 'dashboard/dashboard.html', {
        'stats': stats,
        'orders': Order.objects.select_related('user')[:10],
    })


@staff_required
def order_list(request):
    orders = Order.objects.all()
    status = request.GET.get('status')
    date = request.GET.get('date')
    if status:
        orders = orders.filter(status=status)
    if date:
        orders = orders.filter(created_at__date=date)
    return render(request, 'dashboard/orders.html', {'orders': orders})


@staff_required
def update_order(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save(update_fields=['status', 'updated_at'])
    return redirect('dashboard:orders')


@staff_required
def customers(request):
    return render(request, 'dashboard/customers.html', {'customers': User.objects.filter(is_staff=False).select_related('profile')})


@staff_required
def payments(request):
    return render(request, 'dashboard/payments.html', {'payments': Payment.objects.select_related('order')})
