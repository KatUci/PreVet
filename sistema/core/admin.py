from django.contrib import admin

from .models import PagoSuscripcion, SolicitudPlan, Suscripcion


class PagoEnLinea(admin.TabularInline):
    model = PagoSuscripcion
    extra = 0
    readonly_fields = ('fecha',)


@admin.register(Suscripcion)
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ('plan', 'precio_mensual', 'inicio_prueba', 'pagado_hasta')
    inlines = [PagoEnLinea]


@admin.register(SolicitudPlan)
class SolicitudPlanAdmin(admin.ModelAdmin):
    """Veterinarias que pidieron un plan desde la página pública."""
    list_display = ('nombre_veterinaria', 'plan', 'responsable', 'telefono', 'correo', 'estado', 'creada')
    list_filter = ('estado', 'plan')
    list_editable = ('estado',)
    search_fields = ('nombre_veterinaria', 'responsable', 'rut_empresa', 'correo')
    readonly_fields = ('creada',)
