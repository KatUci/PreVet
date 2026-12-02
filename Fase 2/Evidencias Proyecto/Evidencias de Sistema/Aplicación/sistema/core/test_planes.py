"""Pruebas de la página pública de planes y de la contratación en tres pasos."""

from django.test import TestCase

from .models import SolicitudPlan, Suscripcion
from .test_suscripcion import vencer

DATOS = {
    'nombre_veterinaria': 'Clínica Veterinaria Los Aromos',
    'responsable': 'Paula Rojas',
    'rut_empresa': '76.123.456-0',
    'correo': 'contacto@losaromos.cl',
    'telefono': '+56 9 8765 4321',
}


class PaginaDePlanesTest(TestCase):

    def test_muestra_los_tres_planes_con_sus_precios(self):
        respuesta = self.client.get('/planes/')
        for texto in ('Básico', '$34.990', 'Profesional', '$49.990', 'Clínica Plus', '$69.990',
                      'Más popular', '30 días gratis'):
            self.assertContains(respuesta, texto)

    def test_cada_plan_muestra_su_personalizacion(self):
        respuesta = self.client.get('/planes/')
        self.assertContains(respuesta, 'Marca PreVet')
        self.assertContains(respuesta, 'Logo de la veterinaria')
        self.assertContains(respuesta, 'Logo y nombre de la veterinaria')

    def test_contacto_por_whatsapp_y_por_correo(self):
        r = self.client.get('/planes/')
        self.assertContains(r, 'https://wa.me/56933290847?text=')
        # El mailto queda de respaldo; la ventana deja escribir aunque no haya app de correo configurada.
        self.assertContains(r, 'data-correo="kat.mora@duocuc.cl"')
        self.assertContains(r, 'data-correo="uc.madrid@duocuc.cl"')
        self.assertContains(r, 'href="mailto:kat.mora@duocuc.cl?subject=Cotizaci%C3%B3n%20PreVet"')
        for opcion in ('gmail', 'outlook', 'app', 'copiar'):
            self.assertContains(r, f'data-opcion="{opcion}"')
        self.assertContains(r, 'js/planes.js')

    def test_la_portada_enlaza_a_los_planes(self):
        self.assertContains(self.client.get('/'), 'href="/planes/"')

    def test_google_puede_ver_los_planes_pero_no_la_contratacion(self):
        robots = self.client.get('/robots.txt').content.decode()
        self.assertIn('Allow: /planes/$', robots)
        self.assertIn('Disallow: /planes/contratar/', robots)
        self.assertContains(self.client.get('/sitemap.xml'), '<loc>http://testserver/planes/</loc>')


class ContratacionTest(TestCase):

    def test_contratar_en_tres_pasos_guarda_la_solicitud(self):
        respuesta = self.client.post('/planes/contratar/profesional/', DATOS)
        self.assertRedirects(respuesta, '/planes/contratar/profesional/pago/')
        self.assertContains(self.client.get(respuesta.url), 'Total hoy')

        respuesta = self.client.post('/planes/contratar/profesional/pago/', {'medio_pago': 'transferencia'})
        self.assertRedirects(respuesta, '/planes/bienvenida/')

        solicitud = SolicitudPlan.objects.get()
        self.assertEqual(solicitud.plan, 'profesional')
        self.assertEqual(solicitud.precio_mensual, 49990)
        self.assertEqual(solicitud.medio_pago, 'transferencia')
        self.assertEqual(solicitud.estado, SolicitudPlan.Estado.RECIBIDA)
        self.assertEqual(solicitud.rut_empresa, '76.123.456-0')

        bienvenida = self.client.get('/planes/bienvenida/')
        self.assertContains(bienvenida, '¡Bienvenido a PreVet!')
        self.assertContains(bienvenida, 'Clínica Veterinaria Los Aromos')
        self.assertContains(bienvenida, 'Solicitud recibida')

    def test_rut_con_digito_verificador_incorrecto(self):
        respuesta = self.client.post('/planes/contratar/basico/', {**DATOS, 'rut_empresa': '76.123.456-1'})
        self.assertContains(respuesta, 'el dígito verificador no corresponde')
        self.assertFalse(SolicitudPlan.objects.exists())

    def test_campos_obligatorios_y_telefono_incompleto(self):
        respuesta = self.client.post('/planes/contratar/basico/', {**DATOS, 'responsable': '', 'telefono': '123'})
        self.assertContains(respuesta, 'Este campo es obligatorio')
        self.assertContains(respuesta, 'El teléfono parece incompleto')

    def test_hay_que_elegir_medio_de_pago(self):
        self.client.post('/planes/contratar/plus/', DATOS)
        respuesta = self.client.post('/planes/contratar/plus/pago/', {})
        self.assertContains(respuesta, 'Elige cómo quieres pagar')
        self.assertFalse(SolicitudPlan.objects.exists())

    def test_no_se_salta_el_paso_de_datos(self):
        self.assertRedirects(self.client.get('/planes/contratar/plus/pago/'), '/planes/contratar/plus/')
        self.assertRedirects(self.client.get('/planes/bienvenida/'), '/planes/')

    def test_un_plan_que_no_existe(self):
        self.assertEqual(self.client.get('/planes/contratar/gratis/').status_code, 404)

    def test_se_puede_contratar_aunque_la_clinica_de_la_demo_este_vencida(self):
        vencer(Suscripcion.objects.get())
        self.client.post('/planes/contratar/basico/', DATOS)
        self.client.post('/planes/contratar/basico/pago/', {'medio_pago': 'tarjeta'})
        self.assertEqual(SolicitudPlan.objects.get().plan, 'basico')
