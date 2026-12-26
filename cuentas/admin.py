# cuentas/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import FormularioEntrarAdmin, FormularioUsuarioAdmin
from .models import UsuarioPersonalizado

# El inicio de sesión del admin comparte el límite de intentos con el del panel.
admin.site.login_form = FormularioEntrarAdmin


@admin.register(UsuarioPersonalizado)
class UsuarioPersonalizadoAdmin(UserAdmin):
    form = FormularioUsuarioAdmin
    list_display = ["username", "first_name", "last_name", "email", "rol", "is_active"]
    list_filter = ["rol", "is_active"]
    fieldsets = UserAdmin.fieldsets + (
        ("Rol en el panel", {"fields": ["rol"]}),
        ("Datos de redacción predeterminados", {
            "fields": ["credito_edicion", "credito_redaccion", "credito_fotografia", "credito_webmaster"],
        }),
    )

    def has_delete_permission(self, request, obj=None):
        """Los usuarios se desactivan, no se borran. Sin este permiso tampoco hay borrado masivo."""
        return False
