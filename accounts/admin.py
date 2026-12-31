from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import CustomerProfile


class CustomerProfileInline(admin.StackedInline):
    model = CustomerProfile
    can_delete = False


admin.site.unregister(User)


@admin.register(User)
class CustomerUserAdmin(UserAdmin):
    inlines = [CustomerProfileInline]
