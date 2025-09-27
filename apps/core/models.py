from django.db import models

# Create your models here.
from django.db import models
from apps.profesionales.models import Especialidad

class Empresa(models.Model):
    nombre = models.CharField(max_length=120)
    ruc = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    direccion = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    horario = models.CharField(max_length=200, blank=True)


class Meta:
    verbose_name = 'Empresa'
    verbose_name_plural = 'Empresa'

    def __str__(self):

        return self.nombre


class ServicioOdontologico(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    # ya lo propusimos para poder filtrar por odontólogo
    especialidad = models.ForeignKey(
        Especialidad, on_delete=models.PROTECT,
        related_name='servicios', null=True, blank=True
    )
    # NUEVO: que exige tu form
    duracion_min = models.PositiveIntegerField(
        null=True, blank=True, help_text='Duración estimada en minutos'
    )
    precio_referencial = models.DecimalField(
        max_digits=9, decimal_places=2, null=True, blank=True
    )
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Servicio odontológico'
        verbose_name_plural = 'Servicios odontológicos'

    def __str__(self):
        return f"{self.nombre} — {self.especialidad.nombre}" if self.especialidad_id else self.nombre