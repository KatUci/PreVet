from django.contrib import admin

from .models import PagoSuscripcion, Suscripcion


class PagoEnLinea(admin.TabularInline):
    model = PagoSuscripcion
    extra = 0
    readonly_fields = ('fecha',)


@admin.register(Suscripcion)
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ('plan', 'precio_mensual', 'inicio_prueba', 'pagado_hasta')
    inlines = [PagoEnLinea]
