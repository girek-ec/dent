# apps/contacto/forms.py
from django import forms
from .models import Contacto

class ContactoForm(forms.ModelForm):
    class Meta:
        model = Contacto
        fields = ['nombre', 'email', 'telefono', 'mensaje']
        widgets = {
            'nombre':   forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Tu nombre completo'
            }),
            'email':    forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'tucorreo@dominio.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '+52 55 1234 5678'
            }),
            'mensaje':  forms.Textarea(attrs={
                'class': 'form-control', 'rows': 5, 'placeholder': 'Cuéntanos en qué podemos ayudarte...'
            }),
        }
        labels = {
            'nombre': 'Nombre',
            'email': 'Email',
            'telefono': 'Teléfono',
            'mensaje': 'Mensaje',
        }
