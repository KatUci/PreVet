from django.templatetags.static import static
from django.urls import path
from django.views.generic import RedirectView

from . import importar, views

urlpatterns = [
    path('', views.inicio, name='inicio'),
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
    path('importar/', importar.importar, name='importar'),
    path('importar/plantilla/<str:tipo>/', importar.plantilla, name='importar_plantilla'),
]