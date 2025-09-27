# apps/profesionales/urls.py
from django.urls import path
from . import views

app_name = 'profesionales'

urlpatterns = [
    # Backoffice ya existente
    path('', views.lista, name='lista'),
    path('nuevo/', views.crear, name='nuevo'),
    path('<int:pk>/editar/', views.editar, name='editar'),

    # PÚBLICO
    path('publico/', views.publico, name='publico'),
    path('publico/<int:pk>/', views.publico_detalle, name='publico_detalle'),
]
