"""Pruebas de la suscripción: prueba gratis, pago mensual y solo lectura al vencer."""

from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from usuarios.models import Perfil

from .models import PagoSuscripcion, Suscripcion, sumar_un_mes

CLAVE = 'ClaveSegura.2026'


def crear_admin():
    user = User.objects.create_user('admin.prueba', password=CLAVE, first_name='Ana')
    Perfil.objects.create(usuario=user, rol=Perfil.Rol.ADMINISTRADOR)
    return user


def crear_recepcion():
    user = User.objects.create_user('recepcion.prueba', password=CLAVE, first_name='Rosa')
    Perfil.objects.create(usuario=user, rol=Perfil.Rol.RECEPCIONISTA)
    return user


def vencer(s):
    """Deja la suscripción vencida: la prueba terminó hace 5 días y no hay pagos."""
    s.inicio_prueba = timezone.localdate() - timedelta(days=s.dias_prueba + 5)
    s.pagado_hasta = None
    s.save()


class EstadoTest(TestCase):
    def setUp(self):
        self.s = Suscripcion.objects.get()       # la crea la migración, con la prueba desde hoy

    def test_la_clinica_parte_en_prueba_gratis_de_30_dias(self):
        self.assertEqual(self.s.estado, Suscripcion.Estado.PRUEBA)
        self.assertEqual(self.s.dias_restantes, 30)
        self.assertEqual(self.s.precio_mensual, 34990)

    def test_el_dia_31_sin_pago_queda_vencida(self):
        dia_31 = self.s.inicio_prueba + timedelta(days=30)
        self.assertEqual(self.s.estado_en(dia_31 - timedelta(days=1)), Suscripcion.Estado.PRUEBA)
        self.assertEqual(self.s.estado_en(dia_31), Suscripcion.Estado.VENCIDA)

    def test_los_datos_se_conservan_90_dias_despues_de_vencer(self):
        self.assertEqual(self.s.datos_hasta, self.s.vence + timedelta(days=90))

    def test_pagar_durante_la_prueba_no_pierde_los_dias_gratis(self):
        pago = self.s.registrar_pago(34990)
        self.assertEqual(pago.desde, self.s.fin_prueba)
        self.assertEqual(self.s.estado, Suscripcion.Estado.ACTIVA)

    def test_pagar_vencida_parte_hoy_y_cubre_un_mes(self):
        vencer(self.s)
        hoy = timezone.localdate()
        pago = self.s.registrar_pago(34990)
        self.assertEqual(pago.desde, hoy)
        self.assertEqual(pago.hasta, sumar_un_mes(hoy) - timedelta(days=1))
        self.assertEqual(self.s.estado, Suscripcion.Estado.ACTIVA)

    def test_un_segundo_pago_sigue_desde_el_anterior(self):
        primero = self.s.registrar_pago(34990)
        segundo = self.s.registrar_pago(34990)
        self.assertEqual(segundo.desde, primero.hasta + timedelta(days=1))

    def test_sumar_un_mes_respeta_los_meses_cortos(self):
        self.assertEqual(sumar_un_mes(date(2027, 1, 31)), date(2027, 2, 28))
        self.assertEqual(sumar_un_mes(date(2026, 12, 15)), date(2027, 1, 15))


class SoloLecturaTest(TestCase):
    def setUp(self):
        self.s = Suscripcion.objects.get()

    def datos_registro(self):
        return {'rut': '17.654.321-3', 'nombres': 'María', 'apellidos': 'González', 'email': 'maria@correo.cl',
                'telefono': '+56 9 8765 4321', 'password1': 'GatoAzul.74', 'password2': 'GatoAzul.74',
                'consentimiento': 'on'}

    def test_en_prueba_se_puede_guardar(self):
        self.client.post('/registro/', self.datos_registro())
        self.assertTrue(User.objects.filter(username='17654321-3').exists())

    def test_vencida_no_se_guardan_cambios(self):
        vencer(self.s)
        r = self.client.post('/registro/', self.datos_registro())
        self.assertEqual(r.status_code, 302)
        self.assertFalse(User.objects.filter(username='17654321-3').exists())

    def test_vencida_se_puede_mirar_y_aparece_el_aviso(self):
        vencer(self.s)
        self.client.force_login(crear_recepcion())
        r = self.client.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'El sistema está en solo lectura')

    def test_vencida_igual_se_puede_iniciar_sesion(self):
        vencer(self.s)
        crear_recepcion()
        r = self.client.post('/login/', {'username': 'recepcion.prueba', 'password': CLAVE})
        self.assertEqual(r.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_administracion_renueva_y_el_sistema_se_reactiva(self):
        vencer(self.s)
        self.client.force_login(crear_admin())
        self.client.post('/suscripcion/', {'medio': 'transferencia'})
        self.s.refresh_from_db()
        self.assertEqual(self.s.estado, Suscripcion.Estado.ACTIVA)
        pago = PagoSuscripcion.objects.get()
        self.assertEqual(pago.monto, 34990)
        self.assertEqual(pago.registrado_por.username, 'admin.prueba')


class PantallaSuscripcionTest(TestCase):
    def test_solo_administracion_entra(self):
        self.client.force_login(crear_recepcion())
        self.assertEqual(self.client.get('/suscripcion/').status_code, 403)

    def test_administracion_ve_el_estado_y_el_precio(self):
        self.client.force_login(crear_admin())
        r = self.client.get('/suscripcion/')
        self.assertContains(r, 'Prueba gratis')
        self.assertContains(r, '34.990')

    def test_medio_de_pago_invalido_no_registra(self):
        self.client.force_login(crear_admin())
        self.client.post('/suscripcion/', {'medio': 'cheque'})
        self.assertFalse(PagoSuscripcion.objects.exists())

    def test_sin_suscripcion_no_se_bloquea_nada(self):
        Suscripcion.objects.all().delete()
        self.client.post('/registro/', SoloLecturaTest.datos_registro(self))
        self.assertTrue(User.objects.filter(username='17654321-3').exists())


class FechasVisiblesTest(TestCase):
    def test_el_aviso_muestra_el_ultimo_dia_de_prueba(self):
        s = Suscripcion.objects.get()
        self.assertEqual(s.ultimo_dia_prueba, s.inicio_prueba + timedelta(days=29))
        self.client.force_login(crear_admin())
        r = self.client.get('/suscripcion/')
        self.assertContains(r, f'al {s.ultimo_dia_prueba:%d-%m-%Y}')
