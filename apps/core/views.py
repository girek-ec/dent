from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.urls import reverse

from .models import Empresa, ServicioOdontologico
from .forms import ServicioForm

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

def ingreso(request):
    """
    Página pública con dos caminos:
    - Reservar cita (link público)
    - Ingresar al panel (login de staff)
    """
    return render(request, 'core/ingreso.html')
# Inicio (Home): listado simple de servicios y datos de la marca

def inicio(request):
    marca = Empresa.objects.first()
    servicios = ServicioOdontologico.objects.all()
    contexto = {'marca': marca, 'servicios': servicios}
    return render(request, 'core/home.html', contexto)

def nosotros(request):
    marca = Empresa.objects.first()
    servicios = ServicioOdontologico.objects.all()
    contexto = {'marca': marca, 'servicios': servicios}
    return render(request, 'core/nosotros.html', contexto)


# CRUD mínimo de servicios para demo (crear)
def servicio_crear(request):
    marca = Empresa.objects.first()
    if request.method == 'POST':
        form = ServicioForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('core:inicio')
    else:
        form = ServicioForm()
    contexto = {'form': form, 'marca': marca}
    return render(request, 'core/home.html', contexto)


def doctores_redirect(request):
    """
    Alias público para la lista de profesionales.
    Preserva el querystring (?page=, ?buscar=, etc.).
    """
    url = reverse('profesionales:lista')
    qs = request.META.get('QUERY_STRING')
    if qs:
        url = f"{url}?{qs}"
    return render(request, 'profesionales/publico.html')