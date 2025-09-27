from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'panel'

urlpatterns = [
    # pública
    path('ingreso/', views.ingreso, name='ingreso'),

    # auth
    path('login/',  auth_views.LoginView.as_view(template_name='panel/login.html'),  name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # dashboard + CRUD
    path('', views.dashboard, name='dashboard'),
    path('profesionales/', views.profesionales_lista, name='profesionales_lista'),
    path('profesionales/nuevo/', views.profesionales_crear, name='profesionales_crear'),
    path('profesionales/<int:pk>/editar/', views.profesionales_editar, name='profesionales_editar'),
    path('profesionales/<int:pk>/eliminar/', views.profesionales_eliminar, name='profesionales_eliminar'),

    path('pacientes/', views.pacientes_lista, name='pacientes_lista'),
    path('pacientes/nuevo/', views.pacientes_crear, name='pacientes_crear'),
    path('pacientes/<int:pk>/', views.pacientes_detalle, name='pacientes_detalle'),
    path('pacientes/<int:pk>/editar/', views.pacientes_editar, name='pacientes_editar'),
    path('pacientes/<int:pk>/eliminar/', views.pacientes_eliminar, name='pacientes_eliminar'),

    path('citas/nueva/', views.citas_crear, name='citas_crear'),
    path('citas/<int:pk>/editar/', views.citas_editar, name='citas_editar'),
]
