
from django.contrib import admin
from django.urls import include, path, re_path
from django.conf import settings
from django.views.i18n import set_language
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('i18n/setlang/', set_language, name='set_language'),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('shop/', include('products.urls')),
    path('cart/', include('cart.urls')),
    path('orders/', include('orders.urls')),
    path('payments/', include('payments.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('contact/', include('contact.urls')),

    # Media images
    re_path(
        r'^media/(?P<path>.*)$',
        serve,
        {'document_root': settings.MEDIA_ROOT}
    ),
]
