# cuentas/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import UsuarioPersonalizado


@admin.register(UsuarioPersonalizado)
class UsuarioPersonalizadoAdmin(UserAdmin):
    list_display = ["username", "first_name", "last_name", "email", "is_staff", "is_active"]
    fieldsets = UserAdmin.fieldsets + (
        ("Datos de redacción predeterminados", {
            "fields": ["credito_edicion", "credito_redaccion", "credito_fotografia", "credito_webmaster"],
        }),
    )
