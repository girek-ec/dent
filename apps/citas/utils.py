# apps/citas/utils.py
from datetime import datetime, time, timedelta
from django.utils import timezone

def generar_franjas(fecha, inicio=time(8, 0), fin=time(18, 0), paso_min=30):
    tz = timezone.get_current_timezone()
    inicio_dt = timezone.make_aware(datetime.combine(fecha, inicio), tz)
    fin_dt = timezone.make_aware(datetime.combine(fecha, fin), tz)
    franjas = []
    actual = inicio_dt
    while actual <= fin_dt:
        franjas.append(actual)
        actual = actual + timedelta(minutes=paso_min)
    return franjas
