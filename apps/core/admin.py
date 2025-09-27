from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Empresa, ServicioOdontologico


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ('nombre','telefono','email')


@admin.register(ServicioOdontologico)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'especialidad', 'duracion_min', 'precio_referencial', 'activo')
    list_filter = ('especialidad', 'activo')
    search_fields = ('nombre', 'descripcion')
    list_select_related = ('especialidad',)
    autocomplete_fields = ('especialidad',)
    ordering = ('especialidad__nombre', 'nombre')