from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from citas.forms import DURACION_PORTAL_MIN, CitaPortalForm
from citas.models import Cita
from facturacion.models import Factura
from pacientes.models import Paciente


def es_paciente(user):
    return user.groups.filter(name='Paciente').exists()


def exigir_paciente(user):
    """Exige grupo Paciente y una ficha ligada. Devuelve la ficha del paciente."""
    if not es_paciente(user):
        raise PermissionDenied
    ficha = Paciente.objects.filter(usuario=user, activo=True).first()
    if ficha is None:
        raise PermissionDenied
    return ficha


@login_required
def mis_citas(request):
    ficha = exigir_paciente(request.user)
    citas = (
        Cita.objects.filter(paciente=ficha)
        .select_related('medico')
        .order_by('-inicio')
    )
    contexto = {
        'ficha': ficha,
        'citas': citas,
        'cancelables': (Cita.Estado.SOLICITADA, Cita.Estado.CONFIRMADA),
    }
    return render(request, 'portal/mis_citas.html', contexto)


@login_required
def solicitar_cita(request):
    ficha = exigir_paciente(request.user)
    if request.method == 'POST':
        form = CitaPortalForm(request.POST)
        if form.is_valid():
            cita = form.save(commit=False)
            cita.paciente = ficha
            cita.origen = Cita.Origen.PORTAL
            cita.duracion_min = DURACION_PORTAL_MIN
            cita.save()
            messages.success(request, 'Tu cita fue solicitada. Admisión la confirmará.')
            return redirect('portal:mis_citas')
    else:
        form = CitaPortalForm()
    return render(request, 'portal/solicitar_cita.html', {'form': form})


@login_required
@require_POST
def cancelar_cita(request, pk):
    ficha = exigir_paciente(request.user)
    cita = get_object_or_404(Cita, pk=pk, paciente=ficha)
    try:
        cita.cambiar_estado(Cita.Estado.CANCELADA)
        messages.success(request, 'Tu cita fue cancelada.')
    except ValidationError as error:
        messages.error(request, error.messages[0])
    return redirect('portal:mis_citas')


@login_required
def mis_facturas(request):
    ficha = exigir_paciente(request.user)
    facturas = Factura.objects.filter(paciente=ficha)
    return render(request, 'portal/mis_facturas.html', {'facturas': facturas})


@login_required
def detalle_factura(request, pk):
    ficha = exigir_paciente(request.user)
    factura = get_object_or_404(
        Factura.objects.prefetch_related('cargos', 'pagos'),
        pk=pk,
        paciente=ficha,
    )
    return render(request, 'portal/detalle_factura.html', {'factura': factura})