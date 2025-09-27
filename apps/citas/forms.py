# apps/citas/forms.py
from datetime import timedelta
from django import forms

from apps.citas.models import Cita
from apps.core.models import ServicioOdontologico
from apps.profesionales.models import Odontologo, Especialidad


class CitaForm(forms.ModelForm):
    # Campo virtual para filtrar (no se guarda en la cita)
    especialidad = forms.ModelChoiceField(
        queryset=Especialidad.objects.all(),
        required=False,
        label='Especialidad'
    )

    inicio = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )
    fin = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )

    class Meta:
        model = Cita
        fields = ['paciente', 'especialidad', 'odontologo', 'servicio',
                  'inicio', 'fin', 'estado', 'motivo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Estilos sin filtros de plantilla
        self.fields['paciente'].widget.attrs.update({'class': 'form-select'})
        self.fields['especialidad'].widget.attrs.update({'class': 'form-select'})
        self.fields['odontologo'].widget.attrs.update({'class': 'form-select'})
        self.fields['servicio'].widget.attrs.update({'class': 'form-select'})
        self.fields['inicio'].widget.attrs.update({'class': 'form-control'})
        self.fields['fin'].widget.attrs.update({'class': 'form-control'})
        self.fields['estado'].widget.attrs.update({'class': 'form-select'})
        self.fields['motivo'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Detalle del motivo...'})

        # Listas vacías por defecto: se llenan por AJAX
        self.fields['odontologo'].queryset = Odontologo.objects.none()
        self.fields['servicio'].queryset = ServicioOdontologico.objects.none()

        data = self.data or None
        inst = self.instance if getattr(self.instance, 'pk', None) else None

        # Pre-cargar odontólogos si hay especialidad (POST o instancia)
        esp_id = None
        if data and data.get('especialidad'):
            try:
                esp_id = int(data.get('especialidad'))
            except (TypeError, ValueError):
                esp_id = None
        elif inst and inst.odontologo_id:
            esp_id = inst.odontologo.especialidad_id

        if esp_id:
            self.fields['odontologo'].queryset = (
                Odontologo.objects.filter(especialidad_id=esp_id).order_by('apellidos', 'nombres')
            )

        # Pre-cargar servicios según la especialidad del odontólogo
        od_id = None
        if data and data.get('odontologo'):
            try:
                od_id = int(data.get('odontologo'))
            except (TypeError, ValueError):
                od_id = None
        elif inst and inst.odontologo_id:
            od_id = inst.odontologo_id

        if od_id:
            od = Odontologo.objects.select_related('especialidad').filter(pk=od_id).first()
            if od and od.especialidad_id:
                self.fields['servicio'].queryset = (
                    ServicioOdontologico.objects.filter(
                        especialidad_id=od.especialidad_id, activo=True
                    ).order_by('nombre')
                )

    def clean(self):
        cleaned = super().clean()
        inicio = cleaned.get('inicio')
        fin = cleaned.get('fin')
        od = cleaned.get('odontologo')
        srv = cleaned.get('servicio')

        if inicio and fin and fin <= inicio:
            self.add_error('fin', 'La hora de fin debe ser posterior al inicio.')

        # Coherencia: servicio debe pertenecer a la especialidad del odontólogo
        if od and srv and od.especialidad_id and srv.especialidad_id:
            if od.especialidad_id != srv.especialidad_id:
                self.add_error('servicio', 'El servicio no pertenece a la especialidad del odontólogo.')

        return cleaned

    def save(self, commit=True):
        obj = super().save(commit=False)
        # Si no hay "fin", lo calculamos con la duración del servicio (si existe)
        if not obj.fin and obj.inicio and obj.servicio and obj.servicio.duracion_min:
            obj.fin = obj.inicio + timedelta(minutes=obj.servicio.duracion_min)
        if commit:
            obj.save()
        return obj
