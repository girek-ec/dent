# apps/citas/admin.py
from django.contrib import admin
from django.apps import AppConfig
from apps.citas.models import Cita


class CitasConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.citas'
    verbose_name = 'Citas'


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    date_hierarchy = 'inicio'
    list_display = ('inicio', 'fin', 'paciente', 'odontologo', 'servicio', 'servicio_especialidad', 'estado')
    list_filter = ('estado', 'odontologo__especialidad', 'servicio__especialidad')
    search_fields = ('paciente__nombres', 'paciente__apellidos', 'odontologo__nombres', 'odontologo__apellidos', 'servicio__nombre')
    list_select_related = ('paciente', 'odontologo', 'servicio', 'odontologo__especialidad', 'servicio__especialidad')
    autocomplete_fields = ('paciente', 'odontologo', 'servicio')

    def servicio_especialidad(self, obj):
        if obj.servicio_id and getattr(obj.servicio, 'especialidad_id', None):
            return obj.servicio.especialidad
        if obj.odontologo_id and getattr(obj.odontologo, 'especialidad_id', None):
            return obj.odontologo.especialidad
        return ''
    servicio_especialidad.short_description = 'Especialidad'
