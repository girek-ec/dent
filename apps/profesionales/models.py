# apps/profesionales/models.py
from django.db import models

class Especialidad(models.Model):
    nombre = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Especialidad odontológica'
        verbose_name_plural = 'Especialidades odontológicas'

    def __str__(self):
        return self.nombre


class Odontologo(models.Model):
    nombres = models.CharField(max_length=80)
    apellidos = models.CharField(max_length=80)
    especialidad = models.ForeignKey(Especialidad, on_delete=models.PROTECT, related_name='odontologos')
    telefono = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    color_agenda = models.CharField(max_length=7, default="#0ea5e9")
    foto = models.ImageField(upload_to='odontologos/', blank=True, null=True)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'Odontólogo'
        verbose_name_plural = 'Odontólogos'

    def __str__(self):
        esp = f" — {self.especialidad.nombre}" if getattr(self, "especialidad_id", None) else ""
        nom = f"{self.apellidos}, {self.nombres}".strip(", ")
        return f"{nom}{esp}"
