from django.urls import path
from . import views

app_name = 'contacto'

urlpatterns = [
    path('', views.contacto_form, name='form'),     # ← coincide con {% url 'contacto:form' %}
    path('gracias/', views.gracias, name='gracias'),
]