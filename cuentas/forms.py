# cuentas/forms.py
from django import forms
from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth.forms import AuthenticationForm, UserChangeForm, UserCreationForm
from django.db.models import Q

from .limite import apartar_intento, reiniciar_intentos
from .models import UsuarioPersonalizado


class LimiteIntentosMixin:
    """Bloquea por unos minutos a un usuario desde una IP tras varios intentos fallidos (ver limite.py)."""

    def clean(self):
        nombre = self.cleaned_data.get("username")
        if not nombre or not self.cleaned_data.get("password"):
            return super().clean()
        if not apartar_intento(self.request, nombre):
            raise forms.ValidationError(
                "Demasiados intentos fallidos. Espera unos minutos y vuelve a intentarlo.", code="bloqueado",
            )
        datos = super().clean()  # si falla, lanza el error y el intento queda contado
        reiniciar_intentos(self.request, nombre)
        return datos


class FormularioEntrarAdmin(LimiteIntentosMixin, AdminAuthenticationForm):
    """Inicio de sesión del admin de Django, con el mismo límite de intentos (ver admin.py)."""


class FormularioEntrar(LimiteIntentosMixin, AuthenticationForm):
    """Inicio de sesión del panel: solo entran cuentas de personal (is_staff)."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("Esta cuenta no tiene acceso al panel.", code="sin_acceso")


def otros_administradores_activos(usuario):
    """¿Queda al menos otro administrador activo además de este usuario?"""
    return (
        UsuarioPersonalizado.objects.filter(is_active=True, is_staff=True)
        .filter(Q(is_superuser=True) | Q(rol=UsuarioPersonalizado.Rol.ADMINISTRADOR))
        .exclude(pk=usuario.pk)
        .exists()
    )


def exigir_un_administrador(usuario, sigue_siendo_admin):
    """Error si con este cambio el sistema se quedaría sin administradores activos."""
    if usuario.es_administrador and not sigue_siendo_admin and not otros_administradores_activos(usuario):
        raise forms.ValidationError("Debe quedar al menos un administrador activo.")


def aplicar_rol(usuario):
    """Todo usuario del panel es personal; el administrador además es superusuario (admin de Django)."""
    usuario.is_staff = True
    usuario.is_superuser = usuario.rol == UsuarioPersonalizado.Rol.ADMINISTRADOR


class FormularioNuevoUsuario(UserCreationForm):
    """Alta de un usuario desde el panel (solo administradores)."""

    class Meta(UserCreationForm.Meta):
        model = UsuarioPersonalizado
        fields = ["username", "first_name", "last_name", "email", "rol"]
        labels = {"username": "Usuario", "first_name": "Nombre", "last_name": "Apellidos", "email": "Correo"}
        help_texts = {"username": "Con este nombre inicia sesión. Letras, números y @ . + - _"}

    def save(self, commit=True):
        usuario = super().save(commit=False)
        aplicar_rol(usuario)
        if commit:
            usuario.save()
        return usuario


class FormularioEditarUsuario(forms.ModelForm):
    """Edición de un usuario (solo administradores).

    Nadie puede quitarse a sí mismo el rol de administrador ni desactivarse, y siempre debe
    quedar al menos un administrador activo: así nunca se pierde el acceso al panel.
    """

    class Meta:
        model = UsuarioPersonalizado
        fields = ["first_name", "last_name", "email", "rol", "is_active"]
        labels = {"first_name": "Nombre", "last_name": "Apellidos", "email": "Correo", "is_active": "Cuenta activa"}
        help_texts = {"is_active": "Si la desactivas, ya no podrá iniciar sesión. Sus noticias se conservan."}

    def __init__(self, *args, editor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.editor = editor
        if editor is not None and editor.pk == self.instance.pk:
            for campo in ("rol", "is_active"):
                self.fields[campo].disabled = True
                self.fields[campo].help_text = "No puedes cambiar tu propio rol ni desactivar tu cuenta."

    def clean(self):
        datos = super().clean()
        exigir_un_administrador(
            self.instance,
            datos.get("rol") == UsuarioPersonalizado.Rol.ADMINISTRADOR and datos.get("is_active"),
        )
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        aplicar_rol(usuario)
        if commit:
            usuario.save()
        return usuario


class FormularioUsuarioAdmin(UserChangeForm):
    """Edición de un usuario en el admin de Django, con la misma regla: siempre queda un administrador."""

    class Meta(UserChangeForm.Meta):
        model = UsuarioPersonalizado

    def clean(self):
        datos = super().clean()
        usuario = self.instance

        def valor(campo):
            return datos.get(campo, getattr(usuario, campo))

        exigir_un_administrador(
            usuario,
            valor("rol") == UsuarioPersonalizado.Rol.ADMINISTRADOR
            and valor("is_active")
            and valor("is_staff")  # sin is_staff no puede entrar al panel
            and (valor("is_superuser") or not usuario.is_superuser),
        )
        return datos
