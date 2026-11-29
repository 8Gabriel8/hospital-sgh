from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from recetas.models import Receta

from .models import Dispensacion, Existencia, LineaDispensada


def es_farmaceutico(user):
    return user.groups.filter(name='Farmacéutico').exists()


def exigir_farmaceutico(user):
    if not es_farmaceutico(user):
        raise PermissionDenied


def revisar_existencias(receta):
    lineas = []
    todo_alcanza = True
    for d in receta.detalles.select_related('medicamento'):
        existencia = Existencia.objects.filter(medicamento=d.medicamento).first()
        disponible = existencia.cantidad if existencia else 0
        alcanza = disponible >= d.cantidad
        if not alcanza:
            todo_alcanza = False
        lineas.append({'detalle': d, 'disponible': disponible, 'alcanza': alcanza})
    return lineas, todo_alcanza


@login_required
def lista(request):
    exigir_farmaceutico(request.user)
    base = Receta.objects.select_related('expediente__paciente', 'medico')
    contexto = {
        'pendientes': base.filter(estado=Receta.Estado.EMITIDA).order_by('fecha'),
        'surtidas': base.filter(estado=Receta.Estado.SURTIDA).order_by('-fecha')[:10],
        'existencias': Existencia.objects.select_related('medicamento').order_by(
            'medicamento__nombre'
        ),
    }
    return render(request, 'farmacia/lista.html', contexto)


@login_required
def detalle(request, pk):
    exigir_farmaceutico(request.user)
    receta = get_object_or_404(
        Receta.objects.select_related('expediente__paciente', 'medico'), pk=pk
    )
    lineas, todo_alcanza = revisar_existencias(receta)
    contexto = {
        'receta': receta,
        'paciente': receta.expediente.paciente,
        'lineas': lineas,
        'todo_alcanza': todo_alcanza,
        'dispensacion': Dispensacion.objects.filter(receta=receta).first(),
    }
    return render(request, 'farmacia/detalle.html', contexto)


@login_required
@require_POST
def dispensar(request, pk):
    exigir_farmaceutico(request.user)
    try:
        with transaction.atomic():
            receta = get_object_or_404(Receta.objects.select_for_update(), pk=pk)
            if receta.estado != Receta.Estado.EMITIDA:
                raise ValidationError(
                    'Esta receta ya fue surtida y no puede surtirse de nuevo.'
                )

            detalles = list(receta.detalles.select_related('medicamento'))
            existencias = {}
            faltantes = []
            for d in detalles:
                ex = Existencia.objects.select_for_update().filter(
                    medicamento=d.medicamento
                ).first()
                disponible = ex.cantidad if ex else 0
                if disponible < d.cantidad:
                    faltantes.append(
                        f'{d.medicamento} (pedido {d.cantidad}, disponible {disponible})'
                    )
                existencias[d.pk] = ex
            if faltantes:
                raise ValidationError(
                    'Existencias insuficientes: ' + '; '.join(faltantes) + '.'
                )

            dispensacion = Dispensacion.objects.create(
                receta=receta, farmaceutico=request.user
            )
            bajos = []
            for d in detalles:
                ex = existencias[d.pk]
                ex.cantidad -= d.cantidad
                ex.save(update_fields=['cantidad'])
                LineaDispensada.objects.create(
                    dispensacion=dispensacion,
                    medicamento=d.medicamento,
                    cantidad=d.cantidad,
                )
                if ex.bajo_minimo():
                    bajos.append(str(d.medicamento))
            receta.marcar_surtida()
    except ValidationError as e:
        messages.error(request, ' '.join(e.messages))
        return redirect('farmacia:detalle', pk=pk)

    messages.success(request, 'Receta surtida y existencias actualizadas.')
    if bajos:
        messages.warning(
            request, 'Existencias bajas, conviene reabastecer: ' + ', '.join(bajos) + '.'
        )
    return redirect('farmacia:detalle', pk=pk)