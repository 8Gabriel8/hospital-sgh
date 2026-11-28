from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from farmacia.models import Medicamento

from .models import DetalleReceta, Receta


class RecetaForm(forms.ModelForm):
    class Meta:
        model = Receta
        fields = ['consulta']
        widgets = {'consulta': forms.Select(attrs={'class': 'form-select'})}

    def __init__(self, *args, expediente, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['consulta'].queryset = expediente.consultas.all()
        self.fields['consulta'].required = False
        self.fields['consulta'].empty_label = 'Sin consulta asociada'
        self.fields['consulta'].label = 'Consulta relacionada (opcional)'


class DetalleRecetaForm(forms.ModelForm):
    class Meta:
        model = DetalleReceta
        fields = ['medicamento', 'cantidad', 'dosis']
        widgets = {
            'medicamento': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'dosis': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. 1 tableta cada 8 horas por 5 días',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medicamento'].queryset = Medicamento.objects.filter(activo=True)


class BaseDetalleFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        vistos = []
        for form in self.forms:
            datos = getattr(form, 'cleaned_data', None)
            if not datos:
                continue
            medicamento = datos['medicamento']
            if medicamento in vistos:
                raise ValidationError('No repitas el mismo medicamento en una receta.')
            vistos.append(medicamento)
        if not vistos:
            raise ValidationError(
                'Agrega al menos un medicamento con su cantidad y dosis.'
            )


DetalleFormSet = inlineformset_factory(
    Receta,
    DetalleReceta,
    form=DetalleRecetaForm,
    formset=BaseDetalleFormSet,
    extra=3,
    can_delete=False,
)