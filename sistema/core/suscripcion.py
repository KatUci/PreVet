"""Hace cumplir la suscripción: si venció, PreVet queda en solo lectura.

Se puede mirar todo, pero no guardar cambios. Solo se permite entrar y salir
del sistema, y que Administración registre el pago para reactivarlo al instante.
"""

from django.contrib import messages
from django.db import DatabaseError
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Suscripcion

# Direcciones que siguen funcionando con la suscripción vencida.
# /planes/ es la venta de PreVet a otras veterinarias: no depende de esta clínica.
PERMITIDAS = ('/login/', '/logout/', '/suscripcion/', '/admin/', '/planes/')


def suscripcion_actual():
    # Si la tabla aún no existe (base sin migrar), el sistema funciona como siempre.
    try:
        return Suscripcion.objects.defer('logo').first()
    except DatabaseError:
        return None


class SuscripcionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.suscripcion = None
        if request.user.is_authenticated or request.method == 'POST':
            request.suscripcion = suscripcion_actual()

        s = request.suscripcion
        if (s and request.method == 'POST' and s.estado == Suscripcion.Estado.VENCIDA
                and not request.path.startswith(PERMITIDAS)):
            usuario = request.user
            if usuario.is_authenticated and hasattr(usuario, 'cliente') and not getattr(
                    getattr(usuario, 'perfil', None), 'es_personal', False):
                texto = 'Por ahora no se pueden hacer cambios en línea. Comunícate con la clínica.'
            elif usuario.is_authenticated:
                texto = ('La suscripción de PreVet venció: el sistema quedó en solo lectura. '
                         'Administración puede renovarla en Suscripción.')
            else:
                texto = 'Por ahora no se pueden crear cuentas. Comunícate con la clínica.'
            messages.error(request, texto)
            volver = request.META.get('HTTP_REFERER', '')
            if not url_has_allowed_host_and_scheme(volver, allowed_hosts={request.get_host()},
                                                   require_https=request.is_secure()):
                volver = reverse('inicio')
            return redirect(volver)

        return self.get_response(request)


def aviso_suscripcion(request):
    """Datos para el aviso de arriba de cada página (solo personal de la clínica)."""
    s = getattr(request, 'suscripcion', None)
    if s is None or not request.user.is_authenticated:
        return {}
    return {'suscripcion': s}
