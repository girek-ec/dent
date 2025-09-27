from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from apps.core.models import Empresa
from .models import Odontologo
from .forms import OdontologoForm


def lista(request):
    marca = Empresa.objects.first()
    doctores = Odontologo.objects.all()
    return render(request, 'profesionales/lista.html', {'marca': marca, 'doctores': doctores})


def crear(request):
    marca = Empresa.objects.first()

    if request.method == 'POST':
        form = OdontologoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('profesionales:lista')
    else:
        form = OdontologoForm()
    return render(request, 'profesionales/form.html', {'marca': marca, 'form': form})


def editar(request, pk):
    marca = Empresa.objects.first()
    obj = get_object_or_404(Odontologo, pk=pk)
    if request.method == 'POST':
        form = OdontologoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
        return redirect('profesionales:lista')
    else:
        form = OdontologoForm(instance=obj)
    return render(request, 'profesionales/form.html', {'marca': marca, 'form': form})


# apps/profesionales/views.py (agregar)
from django.db.models import Q
from apps.profesionales.models import Odontologo, Especialidad

def publico(request):
    """
    Listado público de doctores con filtro por especialidad y búsqueda por nombre.
    GET:
      - especialidad: id (opcional)
      - q: texto de búsqueda (opcional)
    """
    marca = Empresa.objects.first()
    especialidades = Especialidad.objects.all()

    esp_id = request.GET.get('especialidad')
    q = request.GET.get('q', '').strip()

    doctores = Odontologo.objects.select_related('especialidad').all()
    if esp_id:
        doctores = doctores.filter(especialidad_id=esp_id)
    if q:
        doctores = doctores.filter(
            Q(nombres__icontains=q) | Q(apellidos__icontains=q) | Q(especialidad__nombre__icontains=q)
        )

    ctx = {
        'marca': marca,
        'especialidades': especialidades,
        'esp_id': int(esp_id) if esp_id else None,
        'q': q,
        'doctores': doctores,
    }
    return render(request, 'profesionales/publico.html', ctx)


def publico_detalle(request, pk):
    """
    Ficha pública del doctor.
    """
    marca = Empresa.objects.first()
    o = get_object_or_404(Odontologo.objects.select_related('especialidad'), pk=pk)
    return render(request, 'profesionales/publico_detalle.html', {'marca': marca, 'o': o})
