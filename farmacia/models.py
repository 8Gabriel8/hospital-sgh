from django.db import models


class Medicamento(models.Model):
    clave = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=150)
    presentacion = models.CharField(max_length=100, blank=True)
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        if self.presentacion:
            return f'{self.nombre} - {self.presentacion}'
        return self.nombre