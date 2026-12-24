# cuentas/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import UsuarioPersonalizado


@admin.register(UsuarioPersonalizado)
class UsuarioPersonalizadoAdmin(UserAdmin):
    list_display = ["username", "first_name", "last_name", "email", "rol", "is_active"]
    list_filter = ["rol", "is_active"]
    fieldsets = UserAdmin.fieldsets + (
        ("Rol en el panel", {"fields": ["rol"]}),
        ("Datos de redacción predeterminados", {
            "fields": ["credito_edicion", "credito_redaccion", "credito_fotografia", "credito_webmaster"],
        }),
    )
