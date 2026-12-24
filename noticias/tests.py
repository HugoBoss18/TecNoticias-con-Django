# noticias/tests.py
import datetime

from django.test import TestCase
from django.urls import reverse

from .models import Noticia


class PruebasPortal(TestCase):
    @classmethod
    def setUpTestData(cls):
        hoy = datetime.date(2026, 12, 1)
        cls.vieja = Noticia.objects.create(titulo="Graduación 2026", fecha=hoy, publicada=True)
        cls.nueva = Noticia.objects.create(titulo="Feria de ciencias", fecha=hoy + datetime.timedelta(days=1), publicada=True)
        cls.borrador = Noticia.objects.create(titulo="Borrador secreto", fecha=hoy, publicada=False)

    def test_portada_y_busqueda_solo_publicadas(self):
        portada = self.client.get(reverse("noticias:portada")).content.decode()
        self.assertIn("Feria de ciencias", portada)
        self.assertNotIn("Borrador secreto", portada)
        datos = self.client.get(reverse("noticias:buscar"), {"texto": "graduación"}).json()
        self.assertEqual(datos["total"], 1)
        self.assertEqual(self.client.get(reverse("noticias:buscar"), {"texto": "secreto"}).json()["total"], 0)

    def test_detalle_suma_lectura_y_oculta_borradores(self):
        respuesta = self.client.get(reverse("noticias:detalle", args=[self.vieja.pk]))
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["siguiente"], self.nueva)
        self.vieja.refresh_from_db()
        self.assertEqual(self.vieja.leida, 1)
        self.assertEqual(self.client.get(reverse("noticias:detalle", args=[self.borrador.pk])).status_code, 404)
