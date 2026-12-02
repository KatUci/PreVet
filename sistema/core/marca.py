"""Logo y nombre de la veterinaria, según su plan.

- Básico: se ve la marca PreVet.
- Profesional: se ve el logo de la veterinaria.
- Clínica Plus: se ve el logo y el nombre de la veterinaria.

PreVet es el nombre del software: se mantiene la frase "Funciona con PreVet".
Si la clínica baja de plan, su logo y su nombre quedan guardados, pero no se muestran.
"""
from io import BytesIO

from django import forms
from django.http import Http404, HttpResponse
from django.urls import reverse
from PIL import Image, ImageOps

from .models import Suscripcion

PESO_MAXIMO = 5 * 1024 * 1024      # 5 MB
LADO_MAXIMO = 400                  # píxeles del lado más largo


class MarcaForm(forms.Form):
    nombre_clinica = forms.CharField(label='Nombre de la veterinaria', max_length=60, required=False,
                                     widget=forms.TextInput(attrs={'placeholder': 'Ej. Clínica Veterinaria Los Aromos'}))
    logo = forms.ImageField(label='Logo de la veterinaria', required=False,
                            help_text='PNG, JPG o WEBP de hasta 5 MB. Ideal: cuadrado y con fondo transparente.')

    def clean_logo(self):
        logo = self.cleaned_data.get('logo')
        if logo and logo.size > PESO_MAXIMO:
            raise forms.ValidationError('El logo pesa más de 5 MB. Elige uno más liviano.')
        return logo


def procesar_logo(archivo):
    """Achica el logo y lo guarda en PNG, conservando la transparencia. Devuelve los bytes."""
    imagen = ImageOps.exif_transpose(Image.open(archivo))
    imagen = imagen.convert('RGBA' if imagen.mode in ('RGBA', 'LA', 'P') else 'RGB')
    imagen.thumbnail((LADO_MAXIMO, LADO_MAXIMO), Image.LANCZOS)
    salida = BytesIO()
    imagen.save(salida, 'PNG', optimize=True)
    return salida.getvalue()


def guardar_marca(s, form):
    """Guarda lo que el plan permite y devuelve qué cambió, para el mensaje."""
    cambios = []
    if s.permite_nombre:
        nombre = form.cleaned_data['nombre_clinica'].strip()
        if nombre != s.nombre_clinica:
            s.nombre_clinica = nombre
            cambios.append('el nombre')
    logo = form.cleaned_data.get('logo')
    if logo and s.permite_logo:
        s.logo = procesar_logo(logo)
        s.logo_version += 1
        cambios.append('el logo')
    s.save(update_fields=['nombre_clinica', 'logo', 'logo_version'])
    return cambios


def quitar_logo(s):
    s.logo = None
    s.logo_version = 0
    s.save(update_fields=['logo', 'logo_version'])


def logo(request):
    """El logo de la veterinaria. Es público: se ve también en el inicio de sesión."""
    s = Suscripcion.objects.only('plan', 'logo', 'logo_version').first()
    if s is None or not s.tiene_logo or not s.permite_logo or not s.logo:
        raise Http404
    respuesta = HttpResponse(bytes(s.logo), content_type='image/png')
    # La dirección cambia con cada logo nuevo (?v=), así que el navegador lo puede guardar.
    respuesta['Cache-Control'] = 'public, max-age=31536000'
    return respuesta


def marca_clinica(request):
    """Para las plantillas: {{ marca.logo }} (dirección o vacío) y {{ marca.nombre }}."""
    s = getattr(request, 'suscripcion', None)
    if s is None:
        try:
            s = Suscripcion.objects.defer('logo').first()
        except Exception:      # base sin migrar: se ve la marca PreVet
            s = None
    if s is None:
        return {'marca': {}}
    return {'marca': {
        'logo': f"{reverse('logo_clinica')}?v={s.logo_version}" if s.permite_logo and s.tiene_logo else '',
        'nombre': s.nombre_clinica if s.permite_nombre else '',
    }}
