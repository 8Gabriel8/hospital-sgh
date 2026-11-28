from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from expedientes.models import Expediente
from expedientes.views import paciente_con_relacion

from .forms import DetalleFormSet, RecetaForm
from .models import Receta


@login_required
def nueva(request, paciente_id):
    paciente = paciente_con_relacion(request, paciente_id)
    expediente, _ = Expediente.objects.get_or_create(paciente=paciente)

    if request.method == 'POST':
        form = RecetaForm(request.POST, expediente=expediente)
        formset = DetalleFormSet(request.POST, instance=Receta())
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                receta = form.save(commit=False)
                receta.expediente = expediente
                receta.medico = request.user
                receta.save()
                formset.instance = receta
                formset.save()
            messages.success(request, 'Receta emitida correctamente.')
            return redirect('recetas:detalle', pk=receta.pk)
    else:
        form = RecetaForm(expediente=expediente)
        formset = DetalleFormSet(instance=Receta())

    return render(request, 'recetas/nueva.html', {
        'paciente': paciente,
        'form': form,
        'formset': formset,
    })


@login_required
def detalle(request, pk):
    receta = get_object_or_404(
        Receta.objects.select_related('expediente__paciente', 'medico'), pk=pk
    )
    paciente = paciente_con_relacion(request, receta.expediente.paciente_id)
    return render(request, 'recetas/detalle.html', {
        'receta': receta,
        'paciente': paciente,
        'detalles': receta.detalles.select_related('medicamento'),
    })