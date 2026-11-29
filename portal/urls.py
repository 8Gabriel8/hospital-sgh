from django.urls import path

from . import views

app_name = 'portal'

urlpatterns = [
    path('', views.mis_citas, name='mis_citas'),
    path('citas/solicitar/', views.solicitar_cita, name='solicitar_cita'),
    path('citas/<int:pk>/cancelar/', views.cancelar_cita, name='cancelar_cita'),
    path('facturas/', views.mis_facturas, name='mis_facturas'),
    path('facturas/<int:pk>/', views.detalle_factura, name='detalle_factura'),
]