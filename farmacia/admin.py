from django.contrib import admin

from .models import Dispensacion, Existencia, LineaDispensada, Medicamento


@admin.register(Medicamento)
class MedicamentoAdmin(admin.ModelAdmin):
    list_display = ('clave', 'nombre', 'presentacion', 'precio_unitario', 'activo')
    search_fields = ('clave', 'nombre')


@admin.register(Existencia)
class ExistenciaAdmin(admin.ModelAdmin):
    list_display = ('medicamento', 'cantidad', 'minimo')


class LineaInline(admin.TabularInline):
    model = LineaDispensada
    extra = 0


@admin.register(Dispensacion)
class DispensacionAdmin(admin.ModelAdmin):
    list_display = ('receta', 'farmaceutico', 'fecha_hora')
    inlines = [LineaInline]