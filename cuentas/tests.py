# cuentas/tests.py
import datetime

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from noticias.models import Noticia

from .models import UsuarioPersonalizado as Usuario


class PruebasRoles(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = Usuario.objects.create_user("admin", password="clave-larga-123", is_staff=True,
                                                rol=Usuario.Rol.ADMINISTRADOR)
        cls.redactor = Usuario.objects.create_user("redactor", password="clave-larga-123", is_staff=True)
        hoy = datetime.date(2026, 12, 1)
        cls.suya = Noticia.objects.create(titulo="De redactor", fecha=hoy, autor=cls.redactor, publicada=True)
        cls.ajena = Noticia.objects.create(titulo="De admin", fecha=hoy, autor=cls.admin, publicada=True)

    def test_redactor_solo_edita_y_elimina_las_suyas(self):
        self.client.force_login(self.redactor)
        self.assertEqual(self.client.get(reverse("panel:editar", args=[self.suya.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("panel:editar", args=[self.ajena.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("panel:estado", args=[self.ajena.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("panel:eliminar", args=[self.ajena.pk])).status_code, 403)
        self.client.post(reverse("panel:eliminar", args=[self.suya.pk]))
        self.assertFalse(Noticia.objects.filter(pk=self.suya.pk).exists())
        self.assertEqual(self.client.get(reverse("cuentas:lista_usuarios")).status_code, 403)

    def test_admin_crea_usuario_y_cambia_su_rol(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("cuentas:nuevo_usuario"), {
            "username": "nuevo", "rol": "redactor",
            "password1": "Una-clave-segura-2026", "password2": "Una-clave-segura-2026",
        })
        nuevo = Usuario.objects.get(username="nuevo")
        self.assertTrue(nuevo.is_staff)
        self.assertFalse(nuevo.es_administrador)
        self.client.post(reverse("cuentas:editar_usuario", args=[nuevo.pk]), {"rol": "administrador", "is_active": "on"})
        nuevo.refresh_from_db()
        self.assertTrue(nuevo.es_administrador)
        self.assertTrue(nuevo.is_superuser)

    def test_siempre_queda_un_administrador(self):
        self.client.force_login(self.admin)
        # Su propio rol no se puede cambiar (campo deshabilitado): sigue siendo administrador.
        self.client.post(reverse("cuentas:editar_usuario", args=[self.admin.pk]), {"rol": "redactor"})
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.es_administrador)
        self.assertTrue(self.admin.is_active)


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "pruebas-login"}},
    DETRAS_DE_PROXY=False,
    SECURE_SSL_REDIRECT=False,
)
class PruebasProteccion(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = Usuario.objects.create_superuser("admin", password="clave-larga-123")

    def setUp(self):
        cache.clear()

    def entrar(self, clave, usuario="admin", url="cuentas:entrar", **extra):
        return self.client.post(reverse(url), {"username": usuario, "password": clave}, **extra)

    def test_limite_de_intentos(self):
        # Entrar bien reinicia la cuenta: 4 fallos + acierto + 5 fallos.
        for _ in range(4):
            self.assertNotContains(self.entrar("mala"), "Demasiados intentos")
        self.assertEqual(self.entrar("clave-larga-123").status_code, 302)
        self.client.logout()
        for _ in range(5):
            self.assertNotContains(self.entrar("mala"), "Demasiados intentos")
        # Bloqueado aunque la contraseña sea correcta, con otra forma de escribir el usuario y en el admin.
        self.assertContains(self.entrar("clave-larga-123"), "Demasiados intentos")
        self.assertContains(self.entrar("clave-larga-123", usuario="ÁDMIN"), "Demasiados intentos")
        self.assertContains(self.entrar("clave-larga-123", url="admin:login"), "Demasiados intentos")
        # Sin proxy no se le cree a X-Forwarded-For; con proxy cuenta la primera IP.
        otra_ip = {"HTTP_X_FORWARDED_FOR": "203.0.113.9, 10.0.0.1"}
        self.assertContains(self.entrar("clave-larga-123", **otra_ip), "Demasiados intentos")
        with override_settings(DETRAS_DE_PROXY=True):
            self.assertEqual(self.entrar("clave-larga-123", **otra_ip).status_code, 302)

    def test_admin_de_django_protege_usuarios(self):
        self.client.force_login(self.admin)
        lista = reverse("admin:cuentas_usuariopersonalizado_changelist")
        editar = reverse("admin:cuentas_usuariopersonalizado_change", args=[self.admin.pk])
        borrar = reverse("admin:cuentas_usuariopersonalizado_delete", args=[self.admin.pk])
        self.assertNotContains(self.client.get(lista), "delete_selected")
        self.assertEqual(self.client.post(borrar, {"post": "yes"}).status_code, 403)

        datos = {
            "username": "admin", "rol": "administrador", "is_active": "on", "is_staff": "on", "is_superuser": "on",
            "date_joined_0": "2026-12-01", "date_joined_1": "10:00:00",
        }
        for cambio in ({"rol": "redactor"}, {"is_superuser": ""}, {"is_active": ""}, {"is_staff": ""}):
            self.assertContains(self.client.post(editar, datos | cambio), "Debe quedar al menos un administrador activo")
        # Con otro administrador activo sí se puede.
        Usuario.objects.create_superuser("otro", password="clave-larga-123")
        self.assertEqual(self.client.post(editar, datos | {"is_superuser": "", "rol": "redactor"}).status_code, 302)
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.es_administrador)
