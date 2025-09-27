from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.utils import timezone

from apps.profesionales.models import Odontologo
from apps.pacientes.models import Paciente
from apps.citas.models import Cita
from apps.citas.forms import CitaForm
from apps.profesionales.forms import OdontologoForm
from django import forms

def _solo_staff(u):
    return u.is_active and u.is_staff

staff_required = [login_required, user_passes_test(_solo_staff)]

# NO poner login_required aquí: es pública
def ingreso(request):
    """Landing para entrar al Panel o ir a reservar cita."""
    return render(request, 'panel/ingreso.html')

# ------- Dashboard -------
@login_required
@user_passes_test(_solo_staff)
def dashboard(request):
    hoy = timezone.localdate()
    total_prof = Odontologo.objects.count()
    total_pac = Paciente.objects.count()
    citas_hoy = Cita.objects.filter(inicio__date=hoy).select_related('paciente','odontologo')[:10]
    ctx = dict(total_prof=total_prof, total_pac=total_pac, citas_hoy=citas_hoy)
    return render(request, 'panel/dashboard.html', ctx)

# ------- Profesionales -------
@login_required
@user_passes_test(_solo_staff)
def profesionales_lista(request):
    q = request.GET.get('q', '').strip()
    qs = Odontologo.objects.select_related('especialidad').all()
    if q:
        qs = qs.filter(
            Q(nombres__icontains=q) |
            Q(apellidos__icontains=q) |
            Q(especialidad__nombre__icontains=q)
        )
    ctx = dict(items=qs.order_by('apellidos','nombres'), q=q)
    return render(request, 'panel/profesionales_list.html', ctx)

@login_required
@user_passes_test(_solo_staff)
def profesionales_crear(request):
    if request.method == 'POST':
        form = OdontologoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profesional creado.')
            return redirect('panel:profesionales_lista')
    else:
        form = OdontologoForm()
    return render(request, 'panel/profesionales_form.html', {'form': form})

@login_required
@user_passes_test(_solo_staff)
def profesionales_editar(request, pk):
    obj = get_object_or_404(Odontologo, pk=pk)
    if request.method == 'POST':
        form = OdontologoForm(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profesional actualizado.')
            return redirect('panel:profesionales_lista')
    else:
        form = OdontologoForm(instance=obj)
    return render(request, 'panel/profesionales_form.html', {'form': form, 'obj': obj})

@login_required
@user_passes_test(_solo_staff)
def profesionales_eliminar(request, pk):
    obj = get_object_or_404(Odontologo, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Profesional eliminado.')
        return redirect('panel:profesionales_lista')
    return render(request, 'panel/confirm_delete.html', {'obj': obj, 'back_url': 'panel:profesionales_lista'})

# ------- Pacientes -------
class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = '__all__'  # evita adivinar campos; ajusta si necesitas

@login_required
@user_passes_test(_solo_staff)
def pacientes_lista(request):
    q = request.GET.get('q', '').strip()
    qs = Paciente.objects.all()
    if q:
        qs = qs.filter(
            Q(nombres__icontains=q) |
            Q(apellidos__icontains=q) |
            Q(telefono__icontains=q) |
            Q(email__icontains=q)
        )
    ctx = dict(items=qs.order_by('apellidos','nombres'), q=q)
    return render(request, 'panel/pacientes_list.html', ctx)

@login_required
@user_passes_test(_solo_staff)
def pacientes_crear(request):
    if request.method == 'POST':
        form = PacienteForm(request.POST, request.FILES)
        if form.is_valid():
            pac = form.save()
            messages.success(request, 'Paciente creado.')
            return redirect('panel:pacientes_detalle', pk=pac.pk)
    else:
        form = PacienteForm()
    return render(request, 'panel/pacientes_form.html', {'form': form})

@login_required
@user_passes_test(_solo_staff)
def pacientes_editar(request, pk):
    pac = get_object_or_404(Paciente, pk=pk)
    if request.method == 'POST':
        form = PacienteForm(request.POST, request.FILES, instance=pac)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paciente actualizado.')
            return redirect('panel:pacientes_detalle', pk=pac.pk)
    else:
        form = PacienteForm(instance=pac)
    return render(request, 'panel/pacientes_form.html', {'form': form, 'obj': pac})

@login_required
@user_passes_test(_solo_staff)
def pacientes_eliminar(request, pk):
    pac = get_object_or_404(Paciente, pk=pk)
    if request.method == 'POST':
        pac.delete()
        messages.success(request, 'Paciente eliminado.')
        return redirect('panel:pacientes_lista')
    return render(request, 'panel/confirm_delete.html', {'obj': pac, 'back_url': 'panel:pacientes_lista'})

@login_required
@user_passes_test(_solo_staff)
def pacientes_detalle(request, pk):
    pac = get_object_or_404(Paciente, pk=pk)
    citas = (Cita.objects
             .filter(paciente=pac)
             .select_related('odontologo','servicio')
             .order_by('-inicio'))
    return render(request, 'panel/pacientes_detalle.html', {'paciente': pac, 'citas': citas})

# ------- Citas (crea/edita) -------
@login_required
@user_passes_test(_solo_staff)
def citas_crear(request):
    initial = {}
    if 'paciente' in request.GET:
        initial['paciente'] = request.GET.get('paciente')

    if request.method == 'POST':
        form = CitaForm(request.POST)
        if form.is_valid():
            cita = form.save()
            messages.success(request, 'Cita creada.')
            return redirect('panel:pacientes_detalle', pk=cita.paciente_id)
    else:
        form = CitaForm(initial=initial)

    return render(request, 'panel/citas_form.html', {'form': form})

@login_required
@user_passes_test(_solo_staff)
def citas_editar(request, pk):
    obj = get_object_or_404(Cita, pk=pk)
    if request.method == 'POST':
        form = CitaForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cita actualizada.')
            return redirect('panel:pacientes_detalle', pk=obj.paciente_id)
    else:
        form = CitaForm(instance=obj)
    return render(request, 'panel/citas_form.html', {'form': form, 'obj': obj})
