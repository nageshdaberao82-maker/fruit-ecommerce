from django.urls import path
from . import views

app_name = 'payments'
urlpatterns = [
    path('create/<uuid:order_id>/', views.create_payment, name='create'),
    path('verify/', views.verify_payment, name='verify'),
]
