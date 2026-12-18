import json
from datetime import timedelta
from decimal import Decimal
from urllib.parse import quote

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from registro.models import Alquiler, Cliente
from .models import Categoria, DisfrazCatalogo, VarianteDisfraz

# --- CONFIGURACIÓN DE LA TIENDA (EDITA ESTOS 3 VALORES) ---
WHATSAPP_TIENDA = "51920605325"   # Código 51 + 9 dígitos sin espacios ni "+"
YAPE_NUMERO = "975663894"
YAPE_TITULAR = "Floricelda Moran"
MINUTOS_PRERESERVA = 20
MAX_PRERESERVAS_POR_CELULAR = 3


def ver_catalogo(request):
    categorias = Categoria.objects.filter(activo_en_web=True)
    cat_id = request.GET.get('cat')
    q = request.GET.get('q', '').strip()

    disfraces_qs = (
        DisfrazCatalogo.objects
        .filter(activo_en_web=True, categoria__activo_en_web=True)
        .select_related('categoria')
        .prefetch_related('variantes')
    )

    if cat_id and cat_id.isdigit():
        disfraces_qs = disfraces_qs.filter(categoria_id=int(cat_id))
    if q:
        disfraces_qs = disfraces_qs.filter(nombre__icontains=q)

    # Calculamos stock total disponible por disfraz para mostrar la etiqueta en la tarjeta
    disfraces = []
    for d in disfraces_qs:
        d.total_disponible = sum(v.stock_disponible for v in d.variantes.all())
        disfraces.append(d)

    wa_consulta = f"https://wa.me/{WHATSAPP_TIENDA}?text={quote('Hola, busco un disfraz que no aparece en el catálogo web.')}"

    return render(request, 'catalogo/lista_catalogo.html', {
        'categorias': categorias,
        'disfraces': disfraces,
        'cat_actual': int(cat_id) if (cat_id and cat_id.isdigit()) else None,
        'q': q,
        'wa_consulta': wa_consulta,
    })


def detalle_disfraz(request, disfraz_id):
    disfraz = get_object_or_404(
        DisfrazCatalogo.objects.select_related('categoria').prefetch_related('variantes'),
        id=disfraz_id,
        activo_en_web=True,
    )

    variantes_data = []
    for v in disfraz.variantes.all():
        variantes_data.append({
            'id': v.id,
            'talla': v.talla,
            'color': v.color_o_estilo,
            'genero': v.genero,
            'precio': float(v.precio_final),
            'disponible': v.stock_disponible,
        })

    return render(request, 'catalogo/detalle_disfraz.html', {
        'disfraz': disfraz,
        'variantes_data': variantes_data,  # <-- sin json.dumps
        'es_talla_unica': disfraz.es_talla_unica,
        'hoy': timezone.localdate().strftime('%Y-%m-%d'),
    })


@require_POST
def crear_prereserva(request):
    variante_id = request.POST.get('variante_id')
    nombre = request.POST.get('nombre', '').strip()
    celular = request.POST.get('celular', '').strip().replace(' ', '')
    fecha_entrega = request.POST.get('fecha_entrega') or None
    observaciones = request.POST.get('observaciones', '').strip()

    try:
        cantidad = int(request.POST.get('cantidad', 1))
        if cantidad < 1:
            raise ValueError
    except ValueError:
        messages.error(request, "La cantidad debe ser al menos 1.")
        return redirect('catalogo:ver_catalogo')

    if not (variante_id and nombre and celular):
        messages.error(request, "Completa tu nombre, celular y selecciona una opción disponible.")
        return redirect(request.META.get('HTTP_REFERER', 'catalogo:ver_catalogo'))

    ahora = timezone.now()

    try:
        with transaction.atomic():
            # Bloqueo de fila para evitar doble reserva simultánea entre web y mostrador
            variante = (
                VarianteDisfraz.objects
                .select_for_update()
                .select_related('disfraz')
                .get(id=variante_id)
            )

            # Límite anti-abuso por número de celular
            activas_celular = Cliente.objects.filter(
                celular=celular,
                estado='PRE_RESERVADO',
                expira_en__gt=ahora,
            ).count()
            if activas_celular >= MAX_PRERESERVAS_POR_CELULAR:
                messages.error(
                    request,
                    "Ya tienes varias pre-reservas activas. Confirma o espera a que venzan antes de crear otra."
                )
                return redirect('catalogo:detalle_disfraz', disfraz_id=variante.disfraz_id)

            if variante.stock_disponible < cantidad:
                messages.error(
                    request,
                    f"Lo sentimos, solo quedan {variante.stock_disponible} unidad(es) disponibles de esta opción."
                )
                return redirect('catalogo:detalle_disfraz', disfraz_id=variante.disfraz_id)

            precio_unit = variante.precio_final
            total = precio_unit * Decimal(cantidad)

            cliente = Cliente.objects.create(
                fecha=timezone.localdate(),
                nombre=nombre,
                celular=celular,
                a_cuenta=Decimal('0.00'),
                resta=total,
                total=total,
                estado='PRE_RESERVADO',
                expira_en=ahora + timedelta(minutes=MINUTOS_PRERESERVA),
            )
            cliente.codigo_ticket = f"RES-{cliente.id}"
            cliente.save(update_fields=['codigo_ticket'])

            Alquiler.objects.create(
                cliente=cliente,
                variante=variante,
                disfraz=str(variante),
                talla=variante.talla,
                genero=variante.genero,
                estado='S',
                cantidad=cantidad,
                precio=precio_unit,
                fecha_entrega=fecha_entrega or timezone.localdate(),
                observaciones=observaciones,
            )

        return redirect('catalogo:ver_ticket', codigo=cliente.codigo_ticket)

    except VarianteDisfraz.DoesNotExist:
        messages.error(request, "La opción seleccionada ya no existe.")
        return redirect('catalogo:ver_catalogo')


def ver_ticket(request, codigo):
    cliente = get_object_or_404(Cliente, codigo_ticket=codigo)
    alquileres = cliente.alquileres.select_related('variante', 'variante__disfraz')

    ahora = timezone.now()
    if cliente.estado == 'PRE_RESERVADO' and cliente.expira_en:
        segundos_restantes = max(int((cliente.expira_en - ahora).total_seconds()), 0)
    else:
        segundos_restantes = 0

    expirado = (cliente.estado == 'EXPIRADO') or (
        cliente.estado == 'PRE_RESERVADO' and segundos_restantes == 0
    )

    detalle_txt = ", ".join(f"{a.cantidad}x {a.disfraz}" for a in alquileres)
    mensaje_wa = (
        f"Hola! Generé el ticket #{cliente.codigo_ticket} a nombre de {cliente.nombre} "
        f"({detalle_txt} - Total S/ {cliente.total}). Adjunto mi comprobante de Yape."
    )
    wa_link = f"https://wa.me/{WHATSAPP_TIENDA}?text={quote(mensaje_wa)}"

    return render(request, 'catalogo/ticket_reserva.html', {
        'cliente': cliente,
        'alquileres': alquileres,
        'segundos_restantes': segundos_restantes,
        'expirado': expirado,
        'yape_numero': YAPE_NUMERO,
        'yape_titular': YAPE_TITULAR,
        'wa_link': wa_link,
    })
