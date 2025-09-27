# apps/citas/views.py
# apps/citas/views.py
from datetime import date, datetime, timedelta, time as dt_time
from urllib.parse import quote

from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.utils import timezone

from apps.core.models import Empresa, ServicioOdontologico
from apps.profesionales.models import Odontologo, Especialidad
from .models import Cita
from .forms import CitaForm
from .utils import generar_franjas



def calendario(request):
    """
    Vista semanal (lunes a domingo) con filtros por especialidad y doctor.
    Compacta (contenedor scrollable) y con navegación de semanas.
    """
    marca = Empresa.objects.first()

    # ---- Fecha ancla (por defecto hoy) ----
    fecha_str = request.GET.get('fecha')
    if fecha_str:
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
        except ValueError:
            fecha = timezone.localdate()
    else:
        try:
            y = int(request.GET.get('y', timezone.localtime().year))
            m = int(request.GET.get('m', timezone.localtime().month))
            d = int(request.GET.get('d', timezone.localtime().day))
            fecha = date(y, m, d)
        except Exception:
            fecha = timezone.localdate()

    # ---- Semana (lunes-domingo) ----
    semana_inicio = fecha - timedelta(days=fecha.weekday())  # lunes
    semana_fin = semana_inicio + timedelta(days=6)           # domingo

    def _aware(dt_date, dt_time):
        naive = datetime.combine(dt_date, dt_time)
        return timezone.make_aware(naive, timezone.get_current_timezone())

    rango_ini = _aware(semana_inicio, dt_time.min)
    rango_fin = _aware(semana_fin, dt_time.max)

    # ---- Filtros ----
    esp_id = request.GET.get('especialidad')
    od_id = request.GET.get('odontologo')

    qs = (Cita.objects
          .select_related('paciente', 'odontologo', 'servicio')
          .filter(inicio__gte=rango_ini, inicio__lte=rango_fin)
          .order_by('inicio'))

    if esp_id:
        try:
            esp_id_int = int(esp_id)
            qs = qs.filter(odontologo__especialidad_id=esp_id_int)
        except (TypeError, ValueError):
            esp_id_int = None
    else:
        esp_id_int = None

    if od_id:
        try:
            od_id_int = int(od_id)
            qs = qs.filter(odontologo_id=od_id_int)
        except (TypeError, ValueError):
            od_id_int = None
    else:
        od_id_int = None

    # ---- Mapa (día, hora) -> citas ----
    # clave: (date, 'HH:MM')
    mapa = {}
    for c in qs:
        ini_local = timezone.localtime(c.inicio)
        clave = (ini_local.date(), ini_local.strftime('%H:%M'))
        mapa.setdefault(clave, []).append(c)

    # ---- Franjas horarias (se usan las horas de un día cualquiera) ----
    franjas = generar_franjas(fecha)  # devuelve datetimes de ese día
    horas = [f.strftime('%H:%M') for f in franjas]

    # ---- Días de la semana (para headers) ----
    nombres_es = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
    semana = []
    for i in range(7):
        dia = semana_inicio + timedelta(days=i)
        semana.append({
            'date': dia,
            'nombre': nombres_es[dia.weekday()],
            'fecha_str': dia.strftime('%d/%m/%Y'),
        })

    # ---- Construir filas de la grilla ----
    agenda_rows = []
    for h in horas:
        celdas = []
        for d in semana:
            celdas.append(mapa.get((d['date'], h), []))  # lista de citas o []
        agenda_rows.append({'hora': h, 'celdas': celdas})

    contexto = {
        'marca': marca,
        'fecha': fecha,
        'semana_inicio': semana_inicio,
        'semana_fin': semana_fin,
        'prev_semana': semana_inicio - timedelta(days=7),
        'next_semana': semana_inicio + timedelta(days=7),
        'today': timezone.localdate(),

        'semana': semana,              # headers
        'agenda_rows': agenda_rows,    # filas (hora + 7 columnas)

        'especialidades': Especialidad.objects.all(),
        'odontologos_all': Odontologo.objects.select_related('especialidad').all(),
        'esp_id': esp_id_int,
        'od_id': od_id_int,
    }
    return render(request, 'citas/calendario.html', contexto)


def nueva(request):
    marca = Empresa.objects.first()
    initial = {}
    if 'paciente' in request.GET:
        initial['paciente'] = request.GET.get('paciente')
    if 'inicio' in request.GET:
        initial['inicio'] = request.GET.get('inicio')
    if 'odontologo' in request.GET:
        initial['odontologo'] = request.GET.get('odontologo')

    if request.method == 'POST':
        form = CitaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cita creada correctamente')
            return redirect('citas:calendario')
    else:
        form = CitaForm(initial=initial)

    ctx = {
        'marca': marca,
        'form': form,
        # 👉 IMPORTANTE: para el filtro del modal
        'odontologos_all': Odontologo.objects.select_related('especialidad').all(),
    }
    return render(request, 'citas/form.html', ctx)


def editar(request, pk):
    marca = Empresa.objects.first()
    obj = get_object_or_404(Cita, pk=pk)
    if request.method == 'POST':
        form = CitaForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cita actualizada')
            return redirect('citas:detalle', pk=obj.id)
    else:
        form = CitaForm(instance=obj)
    ctx = {
        'marca': marca,
        'form': form,
        'odontologos_all': Odontologo.objects.select_related('especialidad').all(),
    }
    return render(request, 'citas/form.html', ctx)


from django.utils.formats import date_format

def api_citas(request):
    """
    Devuelve las citas como eventos para FullCalendar.
    Filtro opcional: ?odontologo=<id>
    """
    od = request.GET.get('odontologo')
    qs = (Cita.objects
          .select_related('paciente', 'odontologo', 'servicio')
          .order_by('inicio'))
    if od:
        qs = qs.filter(odontologo_id=od)

    # Colores por estado (paleta fría/verde)
    colores = {
        'reservada':  '#22c55e',  # verde
        'confirmada': '#06b6d4',  # cian
        'cancelada':  '#ef4444',  # rojo suave
        'no_asiste':  '#f59e0b',  # ámbar
        'atendida':   '#3b82f6',  # azul
    }

    events = []
    for c in qs:
        ini = timezone.localtime(c.inicio)
        fin = timezone.localtime(c.fin)
        events.append({
            "id": c.id,
            "title": f"{c.paciente} · {(c.servicio.nombre if c.servicio_id else '').strip()}",
            "start": ini.isoformat(),
            "end":   fin.isoformat(),
            "color": colores.get(c.estado, "#64748b"),
            "extendedProps": {
                "paciente":   str(c.paciente),
                "odontologo": str(c.odontologo),
                "servicio":   c.servicio.nombre if c.servicio_id else "",
                "inicio":     date_format(ini, "DATETIME_FORMAT"),
                "fin":        date_format(fin, "DATETIME_FORMAT"),
                "estado":     c.get_estado_display(),
                "url_detalle": reverse("citas:detalle", args=[c.id]),
                "url_editar":  reverse("citas:editar", args=[c.id]),
            }
        })
    return JsonResponse(events, safe=False)


def detalle(request, pk):
    marca = Empresa.objects.first()
    c = get_object_or_404(Cita, pk=pk)
    return render(request, 'citas/detalle.html', {'marca': marca, 'cita': c})


def cambiar_estado(request, pk, estado):
    c = get_object_or_404(Cita, pk=pk)
    if estado in dict(Cita.ESTADOS):
        c.estado = estado
        c.save(update_fields=['estado'])
        messages.success(request, f'Estado cambiado a {dict(Cita.ESTADOS)[estado]}')
    return redirect('citas:detalle', pk=pk)


def recordatorio_manual(request, pk):
    marca = Empresa.objects.first()
    c = get_object_or_404(Cita, pk=pk)
    fecha = timezone.localtime(c.inicio).strftime('%d/%m/%Y')
    hora = timezone.localtime(c.inicio).strftime('%H:%M')
    link_base = request.build_absolute_uri(reverse('citas:confirmar_publico', args=[str(c.token_confirmacion)]))
    link_confirmar = f"{link_base}?accion=confirmar"
    link_cancelar = f"{link_base}?accion=cancelar"
    texto = (
        f"Hola {c.paciente.nombres}, te recordamos tu cita odontológica el {fecha} a las {hora} con {c.odontologo}. "
        f"¿Podrás asistir?\n✅ Confirmar asistencia: {link_confirmar}\n❌ No podré asistir: {link_cancelar}\n"
    )
    numero = ''.join(ch for ch in (c.paciente.telefono or '') if ch.isdigit())
    wa_link = f"https://wa.me/{numero}?text={quote(texto)}" if numero else ''
    return render(request, 'citas/recordatorio.html', {'marca': marca, 'cita': c, 'texto': texto, 'wa_link': wa_link})


def confirmar_publico(request, token):
    marca = Empresa.objects.first()
    c = get_object_or_404(Cita, token_confirmacion=token)
    accion = request.GET.get('accion')
    if accion == 'confirmar':
        c.estado = 'confirmada'
        c.save(update_fields=['estado'])
        mensaje = '¡Gracias! Tu asistencia ha sido confirmada.'
    elif accion == 'cancelar':
        c.estado = 'cancelada'
        c.save(update_fields=['estado'])
        mensaje = 'Tu cita ha sido cancelada. Si deseas, contáctanos para reprogramar.'
    else:
        mensaje = 'Selecciona una acción.'
    return render(request, 'citas/confirmar_publico.html', {'marca': marca, 'cita': c, 'mensaje': mensaje})


# ---------- APIs para selects dependientes ----------

def api_odontologos_por_especialidad(request):
    esp_id = request.GET.get('especialidad')
    qs = Odontologo.objects.select_related('especialidad')
    if esp_id:
        qs = qs.filter(especialidad_id=esp_id)
    data = [{
        'id': o.id,
        'display': str(o),
        'especialidad': o.especialidad.nombre if o.especialidad_id else ''
    } for o in qs.order_by('apellidos', 'nombres')]
    return JsonResponse({'results': data})


def api_servicios(request):
    """ Devuelve servicios filtrados por odontólogo o por especialidad. """
    esp_id = request.GET.get('especialidad')
    od_id = request.GET.get('odontologo')
    qs = ServicioOdontologico.objects.filter(activo=True)

    if od_id:
        od = Odontologo.objects.select_related('especialidad').filter(pk=od_id).first()
        if od and od.especialidad_id:
            qs = qs.filter(especialidad_id=od.especialidad_id)
        else:
            qs = qs.none()
    elif esp_id:
        qs = qs.filter(especialidad_id=esp_id)

    data = [{'id': s.id, 'nombre': s.nombre, 'duracion': s.duracion_min or 0} for s in qs.order_by('nombre')]
    return JsonResponse({'results': data})


def api_servicios_por_odontologo(request):
    od_id = request.GET.get('odontologo')
    data = {'especialidad': '', 'servicios': []}
    if not od_id:
        return JsonResponse(data)
    od = Odontologo.objects.select_related('especialidad').filter(pk=od_id).first()
    if not od:
        return JsonResponse(data)
    data['especialidad'] = od.especialidad.nombre if od.especialidad_id else ''
    qs = ServicioOdontologico.objects.filter(especialidad_id=od.especialidad_id, activo=True).order_by('nombre')
    data['servicios'] = [{'id': s.id, 'nombre': s.nombre} for s in qs]
    return JsonResponse(data)


