from django.contrib import admin

from .models import Paciente


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ('numero_expediente', 'nombre', 'apellido_paterno', 'usuario')
    search_fields = ('nombre', 'apellido_paterno', 'curp')