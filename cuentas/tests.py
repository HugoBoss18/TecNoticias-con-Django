# cuentas/tests.py
import datetime

from django.test import TestCase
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
