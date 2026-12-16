from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_alquileres, name='listar_alquileres'),
    path('reportes/', views.reporte_ingresos, name='reporte_ingresos'),
    path('registrar/', views.registrar_alquiler, name='registrar_alquiler'),
    #path('alquileres/', views.listar_alquileres, name='listar_alquileres'),
    path('alquiler/<int:id>/', views.detalle_alquiler, name='detalle_alquiler'),
    path('editar/<int:id>/', views.editar_alquiler, name='editar_alquiler'),
    # path('devuelto/<int:id>/', views.marcar_como_devuelto, name='marcar_como_devuelto'),
    path('historial/', views.historial_alquileres, name='historial_alquileres'),
    path('cambiar_estado/<int:id>/<str:nuevo_estado>/', views.cambiar_estado_alquiler, name='cambiar_estado'),

]