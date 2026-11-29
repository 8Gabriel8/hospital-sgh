from django.conf import settings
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


class Existencia(models.Model):
    medicamento = models.OneToOneField(
        Medicamento, on_delete=models.CASCADE, related_name='existencia'
    )
    cantidad = models.PositiveIntegerField(default=0)
    minimo = models.PositiveIntegerField(default=10)

    def bajo_minimo(self):
        return self.cantidad <= self.minimo

    def __str__(self):
        return f'{self.medicamento}: {self.cantidad}'


class Dispensacion(models.Model):
    receta = models.OneToOneField(
        'recetas.Receta', on_delete=models.PROTECT, related_name='dispensacion'
    )
    farmaceutico = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='dispensaciones',
    )
    fecha_hora = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Dispensación de la receta {self.receta_id}'


class LineaDispensada(models.Model):
    dispensacion = models.ForeignKey(
        Dispensacion, on_delete=models.CASCADE, related_name='lineas'
    )
    medicamento = models.ForeignKey(Medicamento, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()

    def __str__(self):
        return f'{self.medicamento} x {self.cantidad}'