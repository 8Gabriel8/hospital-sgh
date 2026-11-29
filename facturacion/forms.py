from decimal import Decimal

from django import forms
from django.forms import inlineformset_factory

from .models import Cargo, Factura, Pago


class FacturaForm(forms.ModelForm):
    class Meta:
        model = Factura
        fields = ['paciente', 'aseguradora', 'estado_cobertura', 'monto_cubierto']
        widgets = {
            'paciente': forms.Select(attrs={'class': 'form-select'}),
            'aseguradora': forms.TextInput(attrs={'class': 'form-control'}),
            'estado_cobertura': forms.Select(attrs={'class': 'form-select'}),
            'monto_cubierto': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['monto_cubierto'].required = False

    def clean(self):
        datos = super().clean()
        cubierto = datos.get('monto_cubierto') or Decimal('0.00')
        # Regla del diseño: solo una cobertura aprobada puede cubrir algo
        if datos.get('estado_cobertura') != Factura.EstadoCobertura.APROBADA:
            cubierto = Decimal('0.00')
        datos['monto_cubierto'] = cubierto
        return datos


class CargoForm(forms.ModelForm):
    class Meta:
        model = Cargo
        fields = ['tipo', 'descripcion', 'cantidad', 'precio_unitario']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'precio_unitario': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}
            ),
        }


CargoFormSet = inlineformset_factory(
    Factura,
    Cargo,
    form=CargoForm,
    extra=3,
    can_delete=False,
    min_num=1,
    validate_min=True,
)


class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = ['monto', 'metodo']
        widgets = {
            'monto': forms.NumberInput(
                attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}
            ),
            'metodo': forms.Select(attrs={'class': 'form-select'}),
        }