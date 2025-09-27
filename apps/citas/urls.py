# apps/citas/urls.py
from django.urls import path
from . import views

app_name = 'citas'

urlpatterns = [
    path('', views.calendario, name='calendario'),
    path('calendario/', views.calendario),

    path('nueva/', views.nueva, name='nueva'),
    path('<int:pk>/', views.detalle, name='detalle'),
    path('<int:pk>/editar/', views.editar, name='editar'),
    path('<int:pk>/estado/<str:estado>/', views.cambiar_estado, name='cambiar_estado'),
    path('<int:pk>/recordatorio/', views.recordatorio_manual, name='recordatorio'),
    path('confirmar/<uuid:token>/', views.confirmar_publico, name='confirmar_publico'),

    # APIs dependientes (selects)
    path('api/odontologos-por-especialidad/', views.api_odontologos_por_especialidad,
         name='api_odontologos_por_especialidad'),
    path('api/servicios/', views.api_servicios, name='api_servicios'),
    path('api/servicios-por-odontologo/', views.api_servicios_por_odontologo,
         name='api_servicios_por_odontologo'),

    # Eventos para FullCalendar
    path('api/citas/', views.api_citas, name='api_citas'),
]
