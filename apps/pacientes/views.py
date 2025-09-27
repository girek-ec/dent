from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from apps.core.models import Empresa
from .models import Paciente
from .forms import PacienteForm


def lista(request):
    marca = Empresa.objects.first()
    q = request.GET.get('q', '').strip()
    if q:
        pacientes = Paciente.objects.filter(apellidos__icontains=q) | Paciente.objects.filter(nombres__icontains=q)
    else:
        pacientes = Paciente.objects.all()
    return render(request, 'pacientes/lista.html', {'marca': marca, 'pacientes': pacientes, 'q': q})


def crear(request):
    marca = Empresa.objects.first()
    if request.method == 'POST':
        form = PacienteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('pacientes:lista')
        else:
            form = PacienteForm()
            return render(request, 'pacientes/form.html', {'marca': marca, 'form': form})


def editar(request, pk):
    marca = Empresa.objects.first()
    obj = get_object_or_404(Paciente, pk=pk)
    if request.method == 'POST':
        form = PacienteForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect('pacientes:lista')
    else:
        form = PacienteForm(instance=obj)
    return render(request, 'pacientes/form.html', {'marca': marca, 'form': form})


def detalle(request, pk):
    marca = Empresa.objects.first()
    obj = get_object_or_404(Paciente, pk=pk)
    return render(request, 'pacientes/detalle.html', {'marca': marca, 'paciente': obj})
