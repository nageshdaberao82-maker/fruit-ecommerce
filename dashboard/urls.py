from django.urls import path
from . import views

app_name = 'dashboard'
urlpatterns = [
    path('', views.dashboard, name='home'),
    path('orders/', views.order_list, name='orders'),
    path('orders/<uuid:order_id>/update/', views.update_order, name='update_order'),
    path('customers/', views.customers, name='customers'),
    path('payments/', views.payments, name='payments'),
]
