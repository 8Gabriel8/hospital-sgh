from django.contrib import admin

from .models import Medicamento


@admin.register(Medicamento)
class MedicamentoAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre', 'presentacion', 'precio_unitario', 'activo')
    search_fields = ('clave', 'nombre')