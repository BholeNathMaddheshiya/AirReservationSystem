from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from accounts import views as account_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', account_views.home_view, name='home'),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('reservations/', include('reservations.urls', namespace='reservations')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
