from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from expedientes.models import Consulta, Expediente
from farmacia.models import Medicamento


class Receta(models.Model):
    class Estado(models.TextChoices):
        EMITIDA = 'EMITIDA', 'Emitida'
        SURTIDA = 'SURTIDA', 'Surtida'

    expediente = models.ForeignKey(
        Expediente, on_delete=models.PROTECT, related_name='recetas'
    )
    consulta = models.ForeignKey(
        Consulta,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='recetas',
    )
    medico = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='recetas_emitidas',
    )
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=10, choices=Estado.choices, default=Estado.EMITIDA
    )

    class Meta:
        ordering = ['-fecha']

    def marcar_surtida(self):
        if self.estado != self.Estado.EMITIDA:
            raise ValidationError('Esta receta ya fue surtida y no puede surtirse de nuevo.')
        self.estado = self.Estado.SURTIDA
        self.save(update_fields=['estado'])

    def __str__(self):
        return f'Receta {self.pk} de {self.expediente.paciente}'


class DetalleReceta(models.Model):
    receta = models.ForeignKey(
        Receta, on_delete=models.CASCADE, related_name='detalles'
    )
    medicamento = models.ForeignKey(Medicamento, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    dosis = models.CharField(max_length=200)

    def __str__(self):
        return f'{self.medicamento} x {self.cantidad}'