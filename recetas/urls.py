from django.urls import path

from . import views

app_name = 'recetas'

urlpatterns = [
    path('paciente/<int:paciente_id>/nueva/', views.nueva, name='nueva'),
    path('<int:pk>/', views.detalle, name='detalle'),
]