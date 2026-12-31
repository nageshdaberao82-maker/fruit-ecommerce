from django.urls import path
from . import views

app_name = 'cart'
urlpatterns = [
    path('', views.cart, name='cart'),
    path('add/<slug:slug>/', views.add, name='add'),
    path('update/<int:product_id>/', views.update, name='update'),
    path('remove/<int:product_id>/', views.remove, name='remove'),
    path('buy-now/<slug:slug>/', views.buy_now, name='buy_now'),
]
