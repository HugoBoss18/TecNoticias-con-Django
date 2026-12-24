# panel/mixins.py
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class PersonalMixin(LoginRequiredMixin):
    """Exige sesión iniciada y cuenta de personal (is_staff).

    - Anónimo: redirige al login.
    - Con sesión pero sin is_staff: 403.
    - El contexto lleva en_panel=True para que _base.html muestre el menú lateral.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_staff:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["en_panel"] = True
        return context


class AdministradorMixin(PersonalMixin):
    """Como PersonalMixin, pero solo para administradores (usuarios y roles). Redactor: 403."""

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_staff and not request.user.es_administrador:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


def noticia_editable(usuario, noticia):
    """Lanza 403 si el usuario no puede editar, publicar o eliminar esa noticia."""
    if not usuario.puede_editar(noticia):
        raise PermissionDenied
    return noticia
