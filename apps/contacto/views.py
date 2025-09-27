from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactoForm
# Si tu base.html requiere 'marca', descomenta estas dos líneas:
# from apps.core.models import Empresa

def contacto_form(request):
    if request.method == 'POST':
        form = ContactoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Gracias! Te contactaremos pronto.')
            return redirect('contacto:gracias')
    else:
        form = ContactoForm()
    ctx = {
        'form': form,
        # 'marca': Empresa.objects.first(),  # si tu layout lo necesita
    }
    return render(request, 'contacto/contacto.html', ctx)

def gracias(request):
    # 'marca': Empresa.objects.first() si tu layout lo necesita
    return render(request, 'contacto/contacto_ok.html')
