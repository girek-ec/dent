from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Paciente


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ('apellidos','nombres','documento','telefono')
    search_fields = ('nombres','apellidos','documento','telefono','email')