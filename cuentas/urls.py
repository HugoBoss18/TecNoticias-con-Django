# cuentas/urls.py
from django.urls import path

from .views import (
    VistaCambiarContrasena, VistaEditarUsuario, VistaEntrar, VistaListaUsuarios, VistaNuevoUsuario,
    VistaRestablecerContrasena, VistaSalir,
)

app_name = "cuentas"

urlpatterns = [
    path("entrar/", VistaEntrar.as_view(), name="entrar"),
    path("salir/", VistaSalir.as_view(), name="salir"),
    path("contrasena/", VistaCambiarContrasena.as_view(), name="cambiar_contrasena"),
    # Usuarios (solo administradores)
    path("usuarios/", VistaListaUsuarios.as_view(), name="lista_usuarios"),
    path("usuarios/nuevo/", VistaNuevoUsuario.as_view(), name="nuevo_usuario"),
    path("usuarios/<int:pk>/editar/", VistaEditarUsuario.as_view(), name="editar_usuario"),
    path("usuarios/<int:pk>/contrasena/", VistaRestablecerContrasena.as_view(), name="restablecer_contrasena"),
]
