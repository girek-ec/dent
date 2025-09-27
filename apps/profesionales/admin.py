# apps/profesionales/admin.py
from django.contrib import admin
from .models import Odontologo, Especialidad

@admin.register(Especialidad)
class EspecialidadAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)

@admin.register(Odontologo)
class OdontologoAdmin(admin.ModelAdmin):
    list_display = ('apellidos', 'nombres', 'especialidad', 'telefono', 'email')
    list_filter = ('especialidad',)
    search_fields = ('apellidos', 'nombres', 'email', 'telefono')
    # Si quieres buscador AJAX para especialidad:
    # autocomplete_fields = ('especialidad',)
