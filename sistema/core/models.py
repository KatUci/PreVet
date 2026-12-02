"""Suscripción de la clínica a PreVet: prueba gratis, pago mensual y vencimiento."""

import calendar
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from .datos_planes import OPCIONES_PLAN, PLANES

PRECIO_MENSUAL = 34990
DIAS_PRUEBA = 30
DIAS_CONSERVACION = 90      # días que se guardan los datos después de vencer


def sumar_un_mes(fecha):
    """El mismo día del mes siguiente (o el último día, si ese mes es más corto)."""
    anio, mes = (fecha.year + 1, 1) if fecha.month == 12 else (fecha.year, fecha.month + 1)
    return fecha.replace(year=anio, month=mes, day=min(fecha.day, calendar.monthrange(anio, mes)[1]))


class Suscripcion(models.Model):
    """La suscripción de la clínica. Hay una sola fila.

    Estados:
    - prueba: dentro de los 30 días gratis.
    - activa: con un mes pagado vigente.
    - vencida: terminó la prueba o el último mes pagado. El sistema queda en
      solo lectura hasta que Administración registra el pago.
    """

    class Estado(models.TextChoices):
        PRUEBA = 'prueba', 'Prueba gratis'
        ACTIVA = 'activa', 'Activa'
        VENCIDA = 'vencida', 'Vencida'

    plan = models.CharField(max_length=20, choices=OPCIONES_PLAN, default='basico')
    precio_mensual = models.PositiveIntegerField(default=PRECIO_MENSUAL)
    inicio_prueba = models.DateField(default=timezone.localdate)
    dias_prueba = models.PositiveSmallIntegerField(default=DIAS_PRUEBA)
    pagado_hasta = models.DateField(null=True, blank=True, help_text='Último día cubierto por los pagos.')

    # Personalización según el plan: Profesional = logo; Clínica Plus = logo y nombre.
    # El logo se guarda en la base (como las fotos de las mascotas), ya achicado.
    nombre_clinica = models.CharField('nombre de la veterinaria', max_length=60, blank=True)
    logo = models.BinaryField(null=True, blank=True, editable=False)
    logo_version = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        verbose_name = 'suscripción'
        verbose_name_plural = 'suscripción'

    def __str__(self):
        return f'{self.get_plan_display()} · {self.get_estado_display()}'

    @property
    def datos_plan(self):
        """Precio, límites y lo que incluye el plan contratado (ver datos_planes.py)."""
        return PLANES.get(self.plan, PLANES['basico'])

    @property
    def permite_logo(self):
        return self.plan in ('profesional', 'plus')

    @property
    def permite_nombre(self):
        return self.plan == 'plus'

    @property
    def tiene_logo(self):
        return self.logo_version > 0

    def cambiar_plan(self, plan):
        """Pasa la clínica a otro plan. Desde el próximo pago se cobra el precio nuevo."""
        self.plan = plan
        self.precio_mensual = PLANES[plan]['precio']
        self.save(update_fields=['plan', 'precio_mensual'])

    @property
    def fin_prueba(self):
        """Primer día sin prueba gratis (el día 31)."""
        return self.inicio_prueba + timedelta(days=self.dias_prueba)

    @property
    def ultimo_dia_prueba(self):
        return self.fin_prueba - timedelta(days=1)

    def estado_en(self, hoy=None):
        hoy = hoy or timezone.localdate()
        if self.pagado_hasta and hoy <= self.pagado_hasta:
            return self.Estado.ACTIVA
        if hoy < self.fin_prueba and not self.pagado_hasta:
            return self.Estado.PRUEBA
        return self.Estado.VENCIDA

    @property
    def estado(self):
        return self.estado_en()

    def get_estado_display(self):
        return self.Estado(self.estado).label

    @property
    def vence(self):
        """Primer día en que el sistema queda en solo lectura si no se paga."""
        if self.pagado_hasta:
            return self.pagado_hasta + timedelta(days=1)
        return self.fin_prueba

    @property
    def ultimo_dia(self):
        """Último día con acceso completo (de prueba o pagado)."""
        return self.vence - timedelta(days=1)

    @property
    def dias_restantes(self):
        return max((self.vence - timezone.localdate()).days, 0)

    @property
    def datos_hasta(self):
        """Hasta cuándo se guardan los datos de una clínica que no renueva."""
        return self.vence + timedelta(days=DIAS_CONSERVACION)

    def registrar_pago(self, monto, usuario=None, medio='transferencia', hoy=None):
        """Agrega un mes pagado.

        Si todavía queda prueba o un mes vigente, el mes nuevo empieza cuando
        terminan; si ya venció, empieza hoy. Así nunca se pierden días.
        """
        hoy = hoy or timezone.localdate()
        desde = max(self.vence, hoy)
        hasta = sumar_un_mes(desde) - timedelta(days=1)
        pago = PagoSuscripcion.objects.create(
            suscripcion=self, monto=monto, medio=medio, desde=desde, hasta=hasta, registrado_por=usuario)
        self.pagado_hasta = hasta
        self.save(update_fields=['pagado_hasta'])
        return pago


class PagoSuscripcion(models.Model):
    """Cada mes que la clínica paga por usar PreVet."""

    class Medio(models.TextChoices):
        TRANSFERENCIA = 'transferencia', 'Transferencia'
        TARJETA = 'tarjeta', 'Tarjeta'
        EFECTIVO = 'efectivo', 'Efectivo'

    suscripcion = models.ForeignKey(Suscripcion, on_delete=models.CASCADE, related_name='pagos')
    fecha = models.DateTimeField(auto_now_add=True)
    monto = models.PositiveIntegerField()
    medio = models.CharField(max_length=20, choices=Medio.choices, default=Medio.TRANSFERENCIA)
    desde = models.DateField()
    hasta = models.DateField()
    registrado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='+')

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'pago de la suscripción'
        verbose_name_plural = 'pagos de la suscripción'

    def __str__(self):
        return f'${self.monto:,} · {self.desde:%d-%m-%Y} al {self.hasta:%d-%m-%Y}'.replace(',', '.')


class SolicitudPlan(models.Model):
    """Una veterinaria que pidió contratar PreVet desde la página pública de planes.

    No cobra nada: los primeros 30 días son gratis. El equipo de PreVet revisa la
    solicitud en /admin/, se comunica con la veterinaria y activa su cuenta.
    """

    class Plan(models.TextChoices):
        BASICO = 'basico', 'Básico'
        PROFESIONAL = 'profesional', 'Profesional'
        PLUS = 'plus', 'Clínica Plus'

    class MedioPago(models.TextChoices):
        TARJETA = 'tarjeta', 'Tarjeta de débito o crédito'
        TRANSFERENCIA = 'transferencia', 'Transferencia bancaria'

    class Estado(models.TextChoices):
        RECIBIDA = 'recibida', 'Solicitud recibida'
        CONTACTADA = 'contactada', 'Contactada'
        ACTIVADA = 'activada', 'Cuenta activada'
        DESCARTADA = 'descartada', 'Descartada'

    plan = models.CharField(max_length=20, choices=Plan.choices)
    precio_mensual = models.PositiveIntegerField(help_text='Precio del plan el día de la solicitud.')
    nombre_veterinaria = models.CharField('nombre de la veterinaria', max_length=120)
    responsable = models.CharField('nombre del responsable', max_length=120)
    rut_empresa = models.CharField('RUT de la empresa', max_length=12)
    correo = models.EmailField('correo electrónico')
    telefono = models.CharField('teléfono', max_length=20)
    medio_pago = models.CharField('medio de pago', max_length=20, choices=MedioPago.choices)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.RECIBIDA)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creada']
        verbose_name = 'solicitud de plan'
        verbose_name_plural = 'solicitudes de planes'

    def __str__(self):
        return f'{self.nombre_veterinaria} · {self.get_plan_display()}'
