from django import forms
from .models import Odontologo


class OdontologoForm(forms.ModelForm):
    class Meta:
        model = Odontologo
        fields = ['nombres', 'apellidos', 'especialidad','telefono','email','color_agenda']