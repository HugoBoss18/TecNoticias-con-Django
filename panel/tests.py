# panel/tests.py
import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from noticias.models import Noticia


class PruebasPanel(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.personal = Usuario.objects.create_user("editor", password="clave-larga-123", is_staff=True,
                                                   rol=Usuario.Rol.ADMINISTRADOR)
        cls.normal = Usuario.objects.create_user("lector", password="clave-larga-123")
        for i in range(20):
            Noticia.objects.create(
                titulo=f"Noticia {i}",
                fecha=datetime.date(2025, 1, 1) + datetime.timedelta(days=i),
                publicada=i % 2 == 0,
            )

    def test_permisos(self):
        url = reverse("panel:inicio")
        self.assertRedirects(self.client.get(url), f"{reverse('cuentas:entrar')}?next={url}")
        self.client.force_login(self.normal)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.personal)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_listado_por_bloques_y_filtros(self):
        self.client.force_login(self.personal)
        url = reverse("panel:listado")
        datos = self.client.get(url).json()
        self.assertEqual((datos["total"], datos["siguiente"], datos["hay_mas"]), (20, 15, True))
        self.assertFalse(self.client.get(url, {"offset": 15}).json()["hay_mas"])
        self.assertEqual(self.client.get(url, {"estado": "0"}).json()["total"], 10)

    def test_rango_de_fechas_invalido(self):
        self.client.force_login(self.personal)
        respuesta = self.client.get(reverse("panel:listado"), {"desde": "2025-02-01", "hasta": "2025-01-01"})
        self.assertEqual(respuesta.status_code, 422)

    def test_cambiar_estado(self):
        self.client.force_login(self.personal)
        noticia = Noticia.objects.filter(publicada=False).first()
        respuesta = self.client.post(reverse("panel:estado", args=[noticia.pk]))
        self.assertTrue(respuesta.json()["publicada"])
        noticia.refresh_from_db()
        self.assertTrue(noticia.publicada)


class PruebasPublicador(TestCase):
    """Guardar una noticia nueva con imagen y eliminarla (borra también el archivo)."""

    def setUp(self):
        import shutil
        import tempfile

        from django.test import override_settings

        carpeta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, carpeta, ignore_errors=True)
        ajuste = override_settings(MEDIA_ROOT=carpeta)
        ajuste.enable()
        self.addCleanup(ajuste.disable)
        self.usuario = get_user_model().objects.create_user("editor", password="clave-larga-123", is_staff=True)
        self.client.force_login(self.usuario)

    def imagen(self):
        import io

        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image

        buffer = io.BytesIO()
        Image.new("RGB", (40, 30), "navy").save(buffer, "PNG")
        return SimpleUploadedFile("foto.png", buffer.getvalue(), content_type="image/png")

    def test_publicar_con_imagen_y_eliminar(self):
        datos = {
            "titulo": "Nueva noticia", "fecha": "2026-12-01", "introduccion": "Resumen",
            "contenido": "<p>Hola</p><script>alert(1)</script>",
            "imagenes": [self.imagen()], "pies": ["Pie de la foto"],
        }
        respuesta = self.client.post(reverse("panel:guardar_nueva"), datos)
        self.assertEqual(respuesta.status_code, 200)
        noticia = Noticia.objects.get(titulo="Nueva noticia")
        self.assertTrue(noticia.publicada)
        self.assertNotIn("<script>", noticia.contenido)
        foto = noticia.fotos.get()
        self.assertEqual(foto.pie, "Pie de la foto")
        self.assertTrue(foto.existe_archivo)

        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("panel:eliminar", args=[noticia.pk]))
        self.assertFalse(Noticia.objects.filter(pk=noticia.pk).exists())
        self.assertFalse(foto.imagen.storage.exists(foto.imagen.name))

    def test_errores_de_validacion(self):
        respuesta = self.client.post(reverse("panel:guardar_nueva"), {"titulo": "", "contenido": "<p> </p>"})
        self.assertEqual(respuesta.status_code, 422)
        errores = respuesta.json()["errores"]
        self.assertIn("titulo", errores)
        self.assertIn("contenido", errores)
        self.assertFalse(Noticia.objects.exists())
