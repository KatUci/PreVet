"""Planes de PreVet y contratación desde la página pública.

La contratación tiene tres pasos:
1. Datos de la veterinaria (se guardan en la sesión).
2. Medio de pago: solo se elige; hoy no se cobra nada por los 30 días gratis.
3. Bienvenida: la solicitud queda guardada y se revisa en /admin/.
"""

import re
from urllib.parse import quote

from django import forms
from django.http import Http404
from django.shortcuts import redirect, render

from mascotas.rut import formatear_rut, limpiar_rut, validar_rut

from .models import DIAS_PRUEBA, SolicitudPlan

# El orden es el de las tarjetas en la página.
PLANES = {
    'basico': {
        'nombre': 'Básico',
        'precio': 34990,
        'para': 'Para clínicas pequeñas',
        'incluye': ['Hasta 3 funcionarios', 'Hasta 1.000 dueños registrados',
                    '2 GB de almacenamiento', 'Marca PreVet'],
    },
    'profesional': {
        'nombre': 'Profesional',
        'precio': 49990,
        'para': 'Para clínicas medianas',
        'incluye': ['Hasta 8 funcionarios', 'Hasta 5.000 dueños registrados',
                    '10 GB de almacenamiento', 'Logo de la veterinaria'],
        'destacado': True,
    },
    'plus': {
        'nombre': 'Clínica Plus',
        'precio': 69990,
        'para': 'Para clínicas grandes y sucursales',
        'incluye': ['Hasta 20 funcionarios', 'Dueños registrados ilimitados',
                    '50 GB de almacenamiento', 'Logo y nombre de la veterinaria'],
    },
}

# Contacto del equipo de PreVet (sección "Contacta con PreVet").
WHATSAPP = '56933290847'
EQUIPO = [
    {'nombre': 'Katalina Mora', 'cargo': 'Encargada de PreVet', 'correo': 'kat.mora@duocuc.cl',
     'telefono': '+56 9 3329 0847'},
    {'nombre': 'Uciell Madrid', 'cargo': 'Encargada de PreVet', 'correo': 'uc.madrid@duocuc.cl'},
]

SESION = 'contratacion_prevet'


def _plan(clave):
    if clave not in PLANES:
        raise Http404('Ese plan no existe.')
    return {'clave': clave, **PLANES[clave]}


class DatosVeterinariaForm(forms.Form):
    nombre_veterinaria = forms.CharField(label='Nombre de la veterinaria', max_length=120,
                                         widget=forms.TextInput(attrs={'placeholder': 'Ej. Clínica Veterinaria Los Aromos'}))
    responsable = forms.CharField(label='Nombre del responsable', max_length=120,
                                  widget=forms.TextInput(attrs={'placeholder': 'Nombre y apellido'}))
    rut_empresa = forms.CharField(label='RUT de la empresa', max_length=14,
                                  widget=forms.TextInput(attrs={'placeholder': '12.345.678-5'}))
    correo = forms.EmailField(label='Correo electrónico',
                              widget=forms.EmailInput(attrs={'placeholder': 'correo@veterinaria.cl'}))
    telefono = forms.CharField(label='Teléfono', max_length=20,
                               widget=forms.TextInput(attrs={'placeholder': '+56 9 1234 5678'}))

    def clean_rut_empresa(self):
        rut = self.cleaned_data['rut_empresa']
        validar_rut(rut)
        return formatear_rut(limpiar_rut(rut))

    def clean_telefono(self):
        telefono = self.cleaned_data['telefono']
        if len(re.sub(r'\D', '', telefono)) < 8:
            raise forms.ValidationError('El teléfono parece incompleto.')
        return telefono


def planes(request):
    """Página pública con los tres planes y el contacto del equipo."""
    mensaje = quote('Hola, quiero saber más sobre los planes de PreVet para mi veterinaria.')
    return render(request, 'core/planes.html', {
        'planes': [_plan(c) for c in PLANES],
        'dias_prueba': DIAS_PRUEBA,
        'equipo': EQUIPO,
        'whatsapp': f'https://wa.me/{WHATSAPP}?text={mensaje}',
    })


def contratar(request, plan):
    """Paso 1: datos de la veterinaria."""
    plan = _plan(plan)
    guardado = request.session.get(SESION, {})
    if request.method == 'POST':
        form = DatosVeterinariaForm(request.POST)
        if form.is_valid():
            request.session[SESION] = {'plan': plan['clave'], **form.cleaned_data}
            return redirect('planes_pago', plan=plan['clave'])
    else:
        datos = {k: v for k, v in guardado.items() if k != 'plan'}
        form = DatosVeterinariaForm(initial=datos)
    return render(request, 'core/planes_contratar.html', {
        'plan': plan, 'form': form, 'dias_prueba': DIAS_PRUEBA, 'paso': 1})


def pago(request, plan):
    """Paso 2: medio de pago. No se cobra: el total de hoy es $0."""
    plan = _plan(plan)
    datos = request.session.get(SESION)
    if not datos:
        return redirect('planes_contratar', plan=plan['clave'])
    error = ''
    if request.method == 'POST':
        medio = request.POST.get('medio_pago')
        if medio in SolicitudPlan.MedioPago.values:
            solicitud = SolicitudPlan.objects.create(
                plan=plan['clave'], precio_mensual=plan['precio'], medio_pago=medio,
                **{k: datos[k] for k in ('nombre_veterinaria', 'responsable', 'rut_empresa', 'correo', 'telefono')})
            del request.session[SESION]
            request.session['solicitud_plan'] = solicitud.pk
            return redirect('planes_bienvenida')
        error = 'Elige cómo quieres pagar tu suscripción.'
    return render(request, 'core/planes_pago.html', {
        'plan': plan, 'dias_prueba': DIAS_PRUEBA, 'paso': 2, 'error': error,
        'medios': SolicitudPlan.MedioPago.choices,
        'elegido': request.POST.get('medio_pago', SolicitudPlan.MedioPago.TARJETA)})


def bienvenida(request):
    """Paso 3: la solicitud quedó recibida."""
    solicitud = SolicitudPlan.objects.filter(pk=request.session.get('solicitud_plan')).first()
    if solicitud is None:
        return redirect('planes')
    return render(request, 'core/planes_bienvenida.html', {
        'solicitud': solicitud, 'dias_prueba': DIAS_PRUEBA, 'paso': 3})
