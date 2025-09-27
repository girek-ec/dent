from django import forms
from .models import Paciente


class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = ['nombres','apellidos','documento','fecha_nacimiento','telefono','email','alergias','antecedentes']