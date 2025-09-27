# apps/core/management/commands/seed_odontologia.py
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.profesionales.models import Especialidad
from apps.core.models import ServicioOdontologico


CATALOGO = [
    {"especialidad": "Odontología general", "servicios": [
        {"nombre": "Consulta inicial / diagnóstico", "duracion_min": 30, "precio_referencial": 20},
        {"nombre": "Urgencias odontológicas", "duracion_min": 30, "precio_referencial": 25},
        {"nombre": "Profilaxis (limpieza) + pulido", "duracion_min": 45, "precio_referencial": 35},
        {"nombre": "Aplicación de flúor", "duracion_min": 15, "precio_referencial": 10},
        {"nombre": "Sellantes de fosas y fisuras", "duracion_min": 20, "precio_referencial": 12},
        {"nombre": "Restauración en resina (una cara)", "duracion_min": 40, "precio_referencial": 35},
        {"nombre": "Restauración en resina (multicaras)", "duracion_min": 60, "precio_referencial": 55},
        {"nombre": "Extracción simple", "duracion_min": 30, "precio_referencial": 40},
        {"nombre": "Radiografía periapical", "duracion_min": 10, "precio_referencial": 5},
        {"nombre": "Férula de bruxismo", "duracion_min": 40, "precio_referencial": 90},
    ]},
    {"especialidad": "Odontopediatría", "servicios": [
        {"nombre": "Control preventivo pediátrico", "duracion_min": 25, "precio_referencial": 18},
        {"nombre": "Profilaxis + flúor pediátrico", "duracion_min": 30, "precio_referencial": 25},
        {"nombre": "Sellantes pediátricos", "duracion_min": 20, "precio_referencial": 12},
        {"nombre": "Resina pediátrica", "duracion_min": 35, "precio_referencial": 30},
        {"nombre": "Pulpotomía", "duracion_min": 45, "precio_referencial": 60},
        {"nombre": "Pulpectomía", "duracion_min": 60, "precio_referencial": 80},
        {"nombre": "Corona pediátrica (acero/zirconio)", "duracion_min": 40, "precio_referencial": 90},
        {"nombre": "Mantenedor de espacio", "duracion_min": 35, "precio_referencial": 70},
    ]},
    {"especialidad": "Ortodoncia", "servicios": [
        {"nombre": "Valoración + estudio ortodoncia", "duracion_min": 45, "precio_referencial": 40},
        {"nombre": "Colocación de brackets metálicos", "duracion_min": 90, "precio_referencial": 350},
        {"nombre": "Colocación de brackets estéticos", "duracion_min": 100, "precio_referencial": 450},
        {"nombre": "Control mensual de ortodoncia", "duracion_min": 20, "precio_referencial": 20},
        {"nombre": "Alineadores: escaneo y planificación", "duracion_min": 60, "precio_referencial": 120},
        {"nombre": "Control de alineadores", "duracion_min": 15, "precio_referencial": 15},
        {"nombre": "Retenedores (fijo o removible)", "duracion_min": 40, "precio_referencial": 80},
    ]},
    {"especialidad": "Endodoncia", "servicios": [
        {"nombre": "Endodoncia unirradicular", "duracion_min": 90, "precio_referencial": 120},
        {"nombre": "Endodoncia birradicular", "duracion_min": 110, "precio_referencial": 160},
        {"nombre": "Endodoncia multirradicular", "duracion_min": 130, "precio_referencial": 200},
        {"nombre": "Retratamiento endodóntico", "duracion_min": 140, "precio_referencial": 220},
        {"nombre": "Apicectomía", "duracion_min": 60, "precio_referencial": 180},
        {"nombre": "Urgencia endodóntica (apertura)", "duracion_min": 30, "precio_referencial": 40},
    ]},
    {"especialidad": "Periodoncia", "servicios": [
        {"nombre": "Raspado y alisado radicular (cuadrante)", "duracion_min": 50, "precio_referencial": 60},
        {"nombre": "Curetaje cerrado", "duracion_min": 45, "precio_referencial": 55},
        {"nombre": "Cirugía periodontal", "duracion_min": 90, "precio_referencial": 220},
        {"nombre": "Injerto de encía", "duracion_min": 120, "precio_referencial": 300},
        {"nombre": "Mantenimiento periodontal", "duracion_min": 40, "precio_referencial": 45},
        {"nombre": "Alargamiento de corona clínica", "duracion_min": 60, "precio_referencial": 150},
    ]},
    {"especialidad": "Cirugía oral y maxilofacial", "servicios": [
        {"nombre": "Extracción quirúrgica", "duracion_min": 45, "precio_referencial": 90},
        {"nombre": "Cordales incluidos (por pieza)", "duracion_min": 60, "precio_referencial": 150},
        {"nombre": "Frenectomía", "duracion_min": 30, "precio_referencial": 120},
        {"nombre": "Regularización ósea", "duracion_min": 45, "precio_referencial": 140},
        {"nombre": "Biopsia oral", "duracion_min": 30, "precio_referencial": 80},
        {"nombre": "Drenaje de absceso", "duracion_min": 20, "precio_referencial": 50},
        {"nombre": "Cirugía apical", "duracion_min": 60, "precio_referencial": 180},
    ]},
    {"especialidad": "Implantología", "servicios": [
        {"nombre": "Valoración implantológica", "duracion_min": 40, "precio_referencial": 40},
        {"nombre": "Implante unitario (colocación)", "duracion_min": 75, "precio_referencial": 600},
        {"nombre": "Pilar + corona sobre implante", "duracion_min": 60, "precio_referencial": 500},
        {"nombre": "Elevación de seno maxilar", "duracion_min": 90, "precio_referencial": 900},
        {"nombre": "Injerto óseo / preservación alveolar", "duracion_min": 60, "precio_referencial": 350},
        {"nombre": "Mantenimiento de implantes", "duracion_min": 30, "precio_referencial": 50},
    ]},
    {"especialidad": "Rehabilitación oral / Prostodoncia", "servicios": [
        {"nombre": "Corona metal-porcelana", "duracion_min": 60, "precio_referencial": 220},
        {"nombre": "Corona cerámica/zirconio", "duracion_min": 60, "precio_referencial": 320},
        {"nombre": "Incrustación (onlay/inlay/overlay)", "duracion_min": 60, "precio_referencial": 180},
        {"nombre": "Carilla de porcelana", "duracion_min": 75, "precio_referencial": 280},
        {"nombre": "Carilla de resina directa", "duracion_min": 50, "precio_referencial": 120},
        {"nombre": "Puente fijo (por pilar)", "duracion_min": 70, "precio_referencial": 200},
        {"nombre": "Prótesis parcial removible", "duracion_min": 90, "precio_referencial": 350},
        {"nombre": "Prótesis total", "duracion_min": 120, "precio_referencial": 450},
        {"nombre": "Rebase/adaptación de prótesis", "duracion_min": 40, "precio_referencial": 80},
    ]},
    {"especialidad": "Estética dental", "servicios": [
        {"nombre": "Blanqueamiento en consultorio", "duracion_min": 60, "precio_referencial": 120},
        {"nombre": "Blanqueamiento ambulatorio (kit)", "duracion_min": 20, "precio_referencial": 90},
        {"nombre": "Diseño de sonrisa (DSD/mock-up)", "duracion_min": 60, "precio_referencial": 150},
        {"nombre": "Gingivectomía estética (por sector)", "duracion_min": 45, "precio_referencial": 130},
        {"nombre": "Cierre de diastemas en resina", "duracion_min": 50, "precio_referencial": 110},
    ]},
    {"especialidad": "ATM y dolor orofacial", "servicios": [
        {"nombre": "Valoración de ATM", "duracion_min": 30, "precio_referencial": 30},
        {"nombre": "Placa neuromiorelajante", "duracion_min": 45, "precio_referencial": 100},
        {"nombre": "Ajuste oclusal selectivo", "duracion_min": 30, "precio_referencial": 60},
        {"nombre": "Terapia miofuncional", "duracion_min": 30, "precio_referencial": 40},
    ]},
    {"especialidad": "Radiología", "servicios": [
        {"nombre": "Periapical", "duracion_min": 10, "precio_referencial": 5},
        {"nombre": "Oclusal", "duracion_min": 10, "precio_referencial": 6},
        {"nombre": "Panorámica (OPG)", "duracion_min": 10, "precio_referencial": 20},
        {"nombre": "Cefalometría", "duracion_min": 10, "precio_referencial": 22},
        {"nombre": "CBCT (área limitada)", "duracion_min": 15, "precio_referencial": 60},
    ]},
]


class Command(BaseCommand):
    help = "Crea/actualiza Especialidades y Servicios odontológicos base."

    def add_arguments(self, parser):
        parser.add_argument(
            "--purge",
            action="store_true",
            help="Desactiva (activo=False) los servicios NO listados en el catálogo."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        created_esps = updated_esps = 0
        created_svcs = updated_svcs = 0

        # 1) Crear/actualizar Especialidades y Servicios
        for grupo in CATALOGO:
            esp_name = grupo["especialidad"].strip()
            esp, esp_created = Especialidad.objects.get_or_create(nombre=esp_name)
            if esp_created:
                created_esps += 1
            else:
                updated_esps += 1

            for item in grupo["servicios"]:
                defaults = {
                    "descripcion": "",
                    "especialidad": esp,
                    "duracion_min": item.get("duracion_min") or 30,
                    "precio_referencial": Decimal(str(item.get("precio_referencial") or 0)),
                    "activo": True,
                }
                svc, created = ServicioOdontologico.objects.get_or_create(
                    nombre=item["nombre"].strip(),
                    defaults=defaults
                )
                if created:
                    created_svcs += 1
                else:
                    changed = False
                    # Sincroniza/actualiza si cambió algo
                    if svc.especialidad_id != esp.id:
                        svc.especialidad = esp
                        changed = True
                    if svc.duracion_min != defaults["duracion_min"]:
                        svc.duracion_min = defaults["duracion_min"]
                        changed = True
                    if str(svc.precio_referencial) != str(defaults["precio_referencial"]):
                        svc.precio_referencial = defaults["precio_referencial"]
                        changed = True
                    if not svc.activo:
                        svc.activo = True
                        changed = True
                    if changed:
                        svc.save()
                        updated_svcs += 1

        # 2) Opcional: desactivar lo que no está en catálogo
        if options.get("purge"):
            nombres_catalogo = {s["nombre"].strip() for g in CATALOGO for s in g["servicios"]}
            qs = ServicioOdontologico.objects.exclude(nombre__in=nombres_catalogo).filter(activo=True)
            purgados = qs.update(activo=False)
            self.stdout.write(self.style.WARNING(f"Servicios desactivados (purge): {purgados}"))

        self.stdout.write(self.style.SUCCESS(
            f"Especialidades creadas={created_esps}, consideradas={created_esps+updated_esps}; "
            f"Servicios creados={created_svcs}, actualizados={updated_svcs}."
        ))
