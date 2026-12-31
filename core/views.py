from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from products.models import Product, Category


def home(request):
    return render(request, 'core/home.html', {
        'featured': Product.objects.filter(status='active', is_featured=True)[:8],
        'bestsellers': Product.objects.filter(status='active')[:8],
        'categories': Category.objects.all()[:8],
    })


def about(request):
    return render(request, 'core/about.html')


def privacy(request):
    return render(request, 'core/privacy.html')


def terms(request):
    return render(request, 'core/terms.html')


def returns(request):
    return render(request, 'core/returns.html')
