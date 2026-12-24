# cuentas/views.py
from django.contrib.auth.views import LoginView, LogoutView

from .forms import FormularioEntrar


class VistaEntrar(LoginView):
    template_name = "registration/login.html"
    authentication_form = FormularioEntrar
    redirect_authenticated_user = True


class VistaSalir(LogoutView):
    """Solo acepta POST (Django 5); el botón está en el menú del usuario."""
