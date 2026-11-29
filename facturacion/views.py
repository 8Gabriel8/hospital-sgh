from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CargoFormSet, FacturaForm, PagoForm
from .models import Factura


def es_cajero(user):
    return user.groups.filter(name='Cajero').exists()


def exigir_cajero(user):
    if not es_cajero(user):
        raise PermissionDenied


@login_required
def lista(request):
    exigir_cajero(request.user)
    facturas = Factura.objects.select_related('paciente')
    contexto = {
        'pendientes': facturas.filter(estado=Factura.Estado.PENDIENTE),
        'pagadas': facturas.filter(estado=Factura.Estado.PAGADA)[:10],
    }
    return render(request, 'facturacion/lista.html', contexto)


@login_required
def nueva(request):
    exigir_cajero(request.user)
    if request.method == 'POST':
        form = FacturaForm(request.POST)
        formset = CargoFormSet(request.POST, instance=Factura())
        if form.is_valid() and formset.is_valid():
            subtotal = sum(
                f['cantidad'] * f['precio_unitario'] for f in formset.cleaned_data if f
            )
            cubierto = form.cleaned_data['monto_cubierto']
            if cubierto > subtotal:
                form.add_error(
                    'monto_cubierto',
                    f'Lo cubierto (${cubierto}) no puede superar el subtotal (${subtotal}).',
                )
            else:
                factura = form.save(commit=False)
                factura.creado_por = request.user
                factura.subtotal = subtotal
                factura.monto_cubierto = cubierto
                factura.total = subtotal - cubierto
                with transaction.atomic():
                    factura.save()
                    formset.instance = factura
                    formset.save()
                messages.success(request, f'Factura {factura.folio} generada.')
                return redirect('facturacion:detalle', pk=factura.pk)
    else:
        form = FacturaForm()
        formset = CargoFormSet(instance=Factura())
    return render(request, 'facturacion/nueva.html', {'form': form, 'formset': formset})


@login_required
def detalle(request, pk):
    exigir_cajero(request.user)
    factura = get_object_or_404(
        Factura.objects.select_related('paciente', 'creado_por'), pk=pk
    )
    contexto = {
        'factura': factura,
        'cargos': factura.cargos.all(),
        'pagos': factura.pagos.select_related('registrado_por'),
        'form_pago': PagoForm(),
    }
    return render(request, 'facturacion/detalle.html', contexto)


@login_required
@require_POST
def pagar(request, pk):
    exigir_cajero(request.user)
    form = PagoForm(request.POST)
    if form.is_valid():
        try:
            with transaction.atomic():
                factura = get_object_or_404(Factura.objects.select_for_update(), pk=pk)
                factura.registrar_pago(
                    form.cleaned_data['monto'],
                    form.cleaned_data['metodo'],
                    request.user,
                )
        except ValidationError as e:
            messages.error(request, ' '.join(e.messages))
        else:
            if factura.estado == Factura.Estado.PAGADA:
                messages.success(request, 'Pago registrado. La factura quedó pagada.')
            else:
                messages.success(
                    request, f'Pago registrado. Saldo pendiente: ${factura.saldo()}.'
                )
    else:
        messages.error(request, 'Revisa el monto y el método de pago.')
    return redirect('facturacion:detalle', pk=pk)