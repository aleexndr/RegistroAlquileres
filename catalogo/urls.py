from django.urls import path
from . import views

app_name = 'catalogo'

urlpatterns = [
    path('', views.ver_catalogo, name='ver_catalogo'),
    path('disfraz/<int:disfraz_id>/', views.detalle_disfraz, name='detalle_disfraz'),
    path('pre-reservar/', views.crear_prereserva, name='crear_prereserva'),
    path('ticket/<str:codigo>/', views.ver_ticket, name='ver_ticket'),
]
