from django.templatetags.static import static
from django.urls import path
from django.views.generic import RedirectView

from . import importar, marca, planes, views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('planes/', planes.planes, name='planes'),
    path('planes/contratar/<str:plan>/', planes.contratar, name='planes_contratar'),
    path('planes/contratar/<str:plan>/pago/', planes.pago, name='planes_pago'),
    path('planes/bienvenida/', planes.bienvenida, name='planes_bienvenida'),
    path('robots.txt', views.robots, name='robots'),
    # Google busca el ícono del sitio en /favicon.ico.
    path('favicon.ico', RedirectView.as_view(url=static('img/favicon.ico'), permanent=True)),
    path('sitemap.xml', views.sitemap, name='sitemap'),
    path('googlee562d0708513dc3a.html', views.verificacion_google),
    path('indicadores/', views.indicadores, name='indicadores'),
    path('buscar/', views.buscar, name='buscar'),
    path('riesgo/', views.riesgo, name='riesgo'),
    path('riesgo/exportar/', views.riesgo_exportar, name='riesgo_exportar'),
    path('riesgo/evaluacion/', views.evaluacion_modelo, name='evaluacion_modelo'),
    path('suscripcion/', views.suscripcion, name='suscripcion'),
    path('marca/logo/', marca.logo, name='logo_clinica'),
    path('importar/', importar.importar, name='importar'),
    path('importar/plantilla/<str:tipo>/', importar.plantilla, name='importar_plantilla'),
]