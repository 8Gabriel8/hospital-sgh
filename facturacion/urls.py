from django.urls import path

from . import views

app_name = 'facturacion'

urlpatterns = [
    path('', views.lista, name='lista'),
    path('nueva/', views.nueva, name='nueva'),
    path('<int:pk>/', views.detalle, name='detalle'),
    path('<int:pk>/pagar/', views.pagar, name='pagar'),
]