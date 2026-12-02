"""Pruebas de la personalización: logo (Profesional) y logo + nombre (Clínica Plus)."""

from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from .models import Suscripcion
from .test_suscripcion import crear_admin, crear_recepcion


def imagen_png(lado=800):
    salida = BytesIO()
    Image.new('RGBA', (lado, lado), (229, 87, 138, 255)).save(salida, 'PNG')
    return SimpleUploadedFile('logo.png', salida.getvalue(), content_type='image/png')


class PersonalizacionTest(TestCase):
    def setUp(self):
        self.s = Suscripcion.objects.get()
        self.client.force_login(crear_admin())

    def subir(self, **datos):
        return self.client.post('/suscripcion/', {'accion': 'marca', **datos})

    def test_basico_no_puede_personalizar(self):
        self.assertContains(self.client.get('/suscripcion/'), 'disponible desde el plan Profesional')
        self.subir(nombre_clinica='Los Aromos', logo=imagen_png())
        self.s.refresh_from_db()
        self.assertFalse(self.s.tiene_logo)
        self.assertEqual(self.s.nombre_clinica, '')
        self.assertEqual(self.client.get('/marca/logo/').status_code, 404)

    def test_profesional_sube_logo_pero_no_nombre(self):
        self.s.cambiar_plan('profesional')
        self.subir(nombre_clinica='Los Aromos', logo=imagen_png())
        self.s.refresh_from_db()
        self.assertTrue(self.s.tiene_logo)
        self.assertEqual(self.s.nombre_clinica, '')
        logo = self.client.get('/marca/logo/')
        self.assertEqual(logo['Content-Type'], 'image/png')
        self.assertLessEqual(max(Image.open(BytesIO(logo.content)).size), 400)    # se achica
        pagina = self.client.get('/suscripcion/')
        self.assertContains(pagina, '/marca/logo/?v=1')
        self.assertContains(pagina, 'Disponible con Clínica Plus')

    def test_plus_cambia_logo_y_nombre_y_se_ven_en_todas_partes(self):
        self.s.cambiar_plan('plus')
        self.subir(nombre_clinica='Clínica Veterinaria Los Aromos', logo=imagen_png())
        pagina = self.client.get('/suscripcion/')
        self.assertContains(pagina, 'Clínica Veterinaria Los Aromos<small>Funciona con PreVet</small>')
        self.client.logout()
        login = self.client.get('/login/')
        self.assertContains(login, 'Clínica Veterinaria Los Aromos')
        self.assertContains(login, '/marca/logo/?v=1')
        self.assertContains(login, 'Funciona con <b>PreVet</b>')

    def test_al_bajar_de_plan_se_guarda_pero_no_se_muestra(self):
        self.s.cambiar_plan('plus')
        self.subir(nombre_clinica='Los Aromos', logo=imagen_png())
        self.s.cambiar_plan('basico')
        self.client.logout()
        login = self.client.get('/login/')
        self.assertNotContains(login, 'Los Aromos')
        self.assertNotContains(login, '/marca/logo/')
        self.assertEqual(self.client.get('/marca/logo/').status_code, 404)
        self.s.refresh_from_db()
        self.assertEqual(self.s.nombre_clinica, 'Los Aromos')      # queda guardado
        self.assertTrue(self.s.tiene_logo)

    def test_quitar_logo(self):
        self.s.cambiar_plan('profesional')
        self.subir(logo=imagen_png())
        self.client.post('/suscripcion/', {'accion': 'quitar_logo'})
        self.s.refresh_from_db()
        self.assertFalse(self.s.tiene_logo)
        self.assertEqual(self.client.get('/marca/logo/').status_code, 404)

    def test_un_archivo_que_no_es_imagen(self):
        self.s.cambiar_plan('profesional')
        self.subir(logo=SimpleUploadedFile('logo.png', b'no soy una imagen', content_type='image/png'))
        self.s.refresh_from_db()
        self.assertFalse(self.s.tiene_logo)

    def test_recepcion_no_puede_personalizar(self):
        self.s.cambiar_plan('plus')
        self.client.force_login(crear_recepcion())
        self.assertNotContains(self.client.get('/suscripcion/'), 'Guardar personalización')
        self.assertEqual(self.subir(nombre_clinica='Otra').status_code, 403)
