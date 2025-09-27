# apps/citas/models.py
import uuid
from django.db import models
from django.utils import timezone
from apps.pacientes.models import Paciente
from apps.profesionales.models import Odontologo
from apps.core.models import ServicioOdontologico


class Cita(models.Model):
    ESTADOS = [
        ('reservada', 'Reservada'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('no_asiste', 'No asiste'),
        ('atendida', 'Atendida'),
    ]
    paciente = models.ForeignKey(Paciente, on_delete=models.PROTECT)
    odontologo = models.ForeignKey(Odontologo, on_delete=models.PROTECT)
    servicio = models.ForeignKey(ServicioOdontologico, on_delete=models.SET_NULL, null=True, blank=True)
    inicio = models.DateTimeField()
    fin = models.DateTimeField()
    estado = models.CharField(max_length=12, choices=ESTADOS, default='reservada')
    motivo = models.CharField(max_length=200, blank=True)
    token_confirmacion = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['inicio']
        verbose_name = 'Cita'
        verbose_name_plural = 'Citas'

    def __str__(self):
        return f"{self.paciente} — {self.inicio:%d/%m/%Y %H:%M} con {self.odontologo}"

    @property
    def fecha(self):
        return timezone.localtime(self.inicio).date()

    def duracion_min(self):
        return int((self.fin - self.inicio).total_seconds() // 60)
