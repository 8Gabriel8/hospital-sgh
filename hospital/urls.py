from django.contrib import admin
from django.urls import include, path

from usuarios import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('pacientes/', include('pacientes.urls')),
    path('citas/', include('citas.urls')),
    path('expedientes/', include('expedientes.urls')),
    path('recetas/', include('recetas.urls')),
    path('farmacia/', include('farmacia.urls')),
    path('facturacion/', include('facturacion.urls')),
    path('portal/', include('portal.urls')),
    path('', views.inicio, name='inicio'),
]