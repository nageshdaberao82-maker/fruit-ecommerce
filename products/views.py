from django.shortcuts import render

# Create your views here.
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from .models import Product, Category


def shop(request):
    products = Product.objects.filter(status='active')
    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category')
    min_price = request.GET.get('min')
    max_price = request.GET.get('max')
    sort = request.GET.get('sort')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    if sort == 'price_low':
        products = products.order_by('price')
    elif sort == 'price_high':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    elif sort == 'featured':
        products = products.filter(is_featured=True)
    page = Paginator(products, 12).get_page(request.GET.get('page'))
    return render(request, 'products/shop.html', {'page': page, 'categories': Category.objects.all()})


def detail(request, slug):
    product = get_object_or_404(Product, slug=slug, status='active')
    related = Product.objects.filter(category=product.category, status='active').exclude(pk=product.pk)[:4]
    return render(request, 'products/detail.html', {'product': product, 'related': related})


def categories(request):
    return render(request, 'products/categories.html', {'categories': Category.objects.prefetch_related('products')})
