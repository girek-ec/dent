# dent/urls.py
from django.contrib import admin
from django.urls import path, include
# from django.views.generic import RedirectView   # <-- quítalo
from apps.core.views import doctores_redirect     # <-- importa la FBV

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls', namespace='core')),

    # Backoffice / CRUD de profesionales
    path('profesionales/', include(('apps.profesionales.urls', 'profesionales'), namespace='profesionales')),

    path('pacientes/', include('apps.pacientes.urls', namespace='pacientes')),

    # Alias público (antes RedirectView) -> ahora FBV
    path('publico/', doctores_redirect, name='doctores'),

    path('citas/', include('apps.citas.urls', namespace='citas')),
    path('contacto/', include('apps.contacto.urls', namespace='contacto')),
    path('panel/', include('apps.panel.urls', namespace='panel')),

]
