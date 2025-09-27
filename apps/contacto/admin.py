# apps/contacto/admin.py
from django.contrib import admin
from .models import Contacto

@admin.register(Contacto)
class ContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'email', 'telefono', 'creado_en')  # sin 'leido' si no existe en el modelo
    list_filter = ('creado_en',)  # ¡tupla!
    search_fields = ('nombre', 'email', 'telefono', 'mensaje')
    readonly_fields = ('creado_en',)
