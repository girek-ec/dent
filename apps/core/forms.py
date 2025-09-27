from django import forms
from .models import ServicioOdontologico


class ServicioForm(forms.ModelForm):
    class Meta:
        model = ServicioOdontologico
        fields = ['nombre','descripcion','especialidad','duracion_min','precio_referencial','activo']
        widgets = {'descripcion': forms.Textarea(attrs={'rows':3})}