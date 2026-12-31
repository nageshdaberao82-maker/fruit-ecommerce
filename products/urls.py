from django.urls import path
from . import views

app_name = 'products'
urlpatterns = [
    path('', views.shop, name='shop'),
    path('categories/', views.categories, name='categories'),
    path('<slug:slug>/', views.detail, name='detail'),
]
