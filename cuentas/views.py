# cuentas/views.py
from django.contrib import messages
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, FormView, ListView, UpdateView

from panel.mixins import AdministradorMixin, PersonalMixin

from .forms import FormularioEditarUsuario, FormularioEntrar, FormularioNuevoUsuario
from .models import UsuarioPersonalizado


class VistaEntrar(LoginView):
    template_name = "registration/login.html"
    authentication_form = FormularioEntrar
    redirect_authenticated_user = True


class VistaSalir(LogoutView):
    """Solo acepta POST (Django 5); el botón está en la barra lateral del panel."""


class VistaCambiarContrasena(PersonalMixin, PasswordChangeView):
    """Cualquier usuario del panel cambia su propia contraseña (sigue con la sesión abierta)."""

    template_name = "cuentas/cambiar_contrasena.html"
    success_url = reverse_lazy("panel:inicio")

    def form_valid(self, form):
        messages.success(self.request, "Cambiamos tu contraseña.")
        return super().form_valid(form)


# ---------------------------------------------------------------- Usuarios (solo administradores)

class VistaListaUsuarios(AdministradorMixin, ListView):
    model = UsuarioPersonalizado
    context_object_name = "usuarios"
    template_name = "cuentas/lista_usuarios.html"
    ordering = ["-is_active", "username"]


class VistaNuevoUsuario(AdministradorMixin, SuccessMessageMixin, CreateView):
    model = UsuarioPersonalizado
    form_class = FormularioNuevoUsuario
    template_name = "cuentas/formulario_usuario.html"
    success_url = reverse_lazy("cuentas:lista_usuarios")
    success_message = "Creamos el usuario «%(username)s»."


class VistaEditarUsuario(AdministradorMixin, SuccessMessageMixin, UpdateView):
    model = UsuarioPersonalizado
    form_class = FormularioEditarUsuario
    template_name = "cuentas/formulario_usuario.html"
    context_object_name = "usuario_editado"
    success_url = reverse_lazy("cuentas:lista_usuarios")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["editor"] = self.request.user
        return kwargs

    def get_success_message(self, cleaned_data):
        return f"Guardamos los cambios de «{self.object.username}»."


class VistaRestablecerContrasena(AdministradorMixin, FormView):
    """El administrador le pone una contraseña nueva a otro usuario (por ejemplo, si la olvidó)."""

    form_class = SetPasswordForm
    template_name = "cuentas/restablecer_contrasena.html"

    def dispatch(self, request, *args, **kwargs):
        self.usuario_editado = get_object_or_404(UsuarioPersonalizado, pk=kwargs["pk"])
        if request.user.is_authenticated and self.usuario_editado.pk == request.user.pk:
            # Para la propia contraseña se usa «Cambiar contraseña», que pide la actual.
            return redirect("cuentas:cambiar_contrasena")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.usuario_editado
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["usuario_editado"] = self.usuario_editado
        return context

    def form_valid(self, form):
        form.save()
        messages.success(self.request, f"Cambiamos la contraseña de «{self.usuario_editado.username}».")
        return redirect("cuentas:lista_usuarios")
