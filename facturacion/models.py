from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from pacientes.models import Paciente

CERO = Decimal('0.00')


class Factura(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        PAGADA = 'PAGADA', 'Pagada'

    class EstadoCobertura(models.TextChoices):
        SIN_COBERTURA = 'SIN_COBERTURA', 'Sin cobertura'
        PENDIENTE = 'PENDIENTE', 'Pendiente de validar'
        APROBADA = 'APROBADA', 'Aprobada'
        RECHAZADA = 'RECHAZADA', 'Rechazada'

    paciente = models.ForeignKey(
        Paciente, on_delete=models.PROTECT, related_name='facturas'
    )
    folio = models.CharField(max_length=20, unique=True, null=True, blank=True, editable=False)
    emision = models.DateTimeField(auto_now_add=True)
    aseguradora = models.CharField(max_length=100, blank=True)
    estado_cobertura = models.CharField(
        max_length=15,
        choices=EstadoCobertura.choices,
        default=EstadoCobertura.SIN_COBERTURA,
    )
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=CERO)
    monto_cubierto = models.DecimalField(
        max_digits=12, decimal_places=2, default=CERO, validators=[MinValueValidator(CERO)]
    )
    total = models.DecimalField(max_digits=12, decimal_places=2, default=CERO)
    estado = models.CharField(
        max_length=10, choices=Estado.choices, default=Estado.PENDIENTE
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='facturas_creadas',
    )

    class Meta:
        ordering = ['-emision']

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.folio:
            self.folio = f'FAC-{self.pk:05d}'
            super().save(update_fields=['folio'])

    def total_pagado(self):
        return self.pagos.aggregate(t=models.Sum('monto'))['t'] or CERO

    def saldo(self):
        return self.total - self.total_pagado()

    @property
    def esta_vencida(self):
        return (
            self.estado == self.Estado.PENDIENTE
            and timezone.now() - self.emision > timedelta(days=30)
        )

    def registrar_pago(self, monto, metodo, usuario):
        if self.estado == self.Estado.PAGADA:
            raise ValidationError('Esta factura ya está pagada.')
        if monto <= 0:
            raise ValidationError('El monto del pago debe ser mayor que cero.')
        saldo = self.saldo()
        if monto > saldo:
            raise ValidationError(
                f'El pago (${monto}) supera el saldo pendiente (${saldo}).'
            )
        pago = Pago.objects.create(
            factura=self, monto=monto, metodo=metodo, registrado_por=usuario
        )
        if self.saldo() <= 0:
            self.estado = self.Estado.PAGADA
            self.save(update_fields=['estado'])
        return pago

    def __str__(self):
        return f'{self.folio} - {self.paciente}'


class Cargo(models.Model):
    class Tipo(models.TextChoices):
        CONSULTA = 'CONSULTA', 'Consulta'
        ESTUDIO = 'ESTUDIO', 'Estudio'
        MEDICAMENTO = 'MEDICAMENTO', 'Medicamento'
        ESTANCIA = 'ESTANCIA', 'Estancia'

    factura = models.ForeignKey(
        Factura, on_delete=models.CASCADE, related_name='cargos'
    )
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    descripcion = models.CharField(max_length=200)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(CERO)]
    )

    @property
    def importe(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f'{self.descripcion} x {self.cantidad}'


class Pago(models.Model):
    class Metodo(models.TextChoices):
        EFECTIVO = 'EFECTIVO', 'Efectivo'
        TARJETA = 'TARJETA', 'Tarjeta'
        TRANSFERENCIA = 'TRANSFERENCIA', 'Transferencia'

    factura = models.ForeignKey(
        Factura, on_delete=models.PROTECT, related_name='pagos'
    )
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    metodo = models.CharField(max_length=15, choices=Metodo.choices)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pagos_registrados',
    )

    class Meta:
        ordering = ['fecha_hora']

    def __str__(self):
        return f'Pago de ${self.monto} a {self.factura.folio}'