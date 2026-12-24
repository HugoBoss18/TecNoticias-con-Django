# cuentas/urls.py
from django.urls import path

from .views import VistaEntrar, VistaSalir

app_name = "cuentas"

urlpatterns = [
    path("entrar/", VistaEntrar.as_view(), name="entrar"),
    path("salir/", VistaSalir.as_view(), name="salir"),
]
