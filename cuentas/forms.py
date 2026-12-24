# cuentas/forms.py
from django import forms
from django.contrib.auth.forms import AuthenticationForm


class FormularioEntrar(AuthenticationForm):
    """Inicio de sesión del panel: solo entran cuentas de personal (is_staff)."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("Esta cuenta no tiene acceso al panel.", code="sin_acceso")
