from datetime import timezone
from django.utils import timezone   # ✅ correcto

from django.db import models

# Create your models here.
from django.db import models

from apps.profesionales.models import Odontologo


class Paciente(models.Model):
    nombres = models.CharField(max_length=120)
    apellidos = models.CharField(max_length=120)
    documento = models.CharField(max_length=20, blank=True, help_text='Cédula u otro ID')
    fecha_nacimiento = models.DateField(null=True, blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    alergias = models.TextField(blank=True)
    antecedentes = models.TextField(blank=True)


    class Meta:
        ordering = ['apellidos','nombres']
        verbose_name = 'Paciente'
        verbose_name_plural = 'Pacientes'


    def __str__(self):
        return f"{self.apellidos}, {self.nombres}"


class ControlClinico(models.Model):
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name='controles')
    odontologo = models.ForeignKey(Odontologo, on_delete=models.PROTECT)
    fecha = models.DateTimeField(default=timezone.now)
    notas = models.TextField(blank=True)
    class Meta:
        ordering = ['-fecha']
