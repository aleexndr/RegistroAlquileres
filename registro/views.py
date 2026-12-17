import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Cliente, Alquiler
from django.db import transaction
from decimal import Decimal
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from django.views.decorators.http import require_POST


# Create your views here.


#Registrar alquileres
def registrar_alquiler(request):

    if request.POST.get("accion") == "guardar" and request.method == 'POST':

        #Datos del cliente
        fecha = request.POST.get('fecha')
        nombre = request.POST.get('nombre')
        celular = request.POST.get('celular')

        #Seccion de pagos
        a_cuenta = Decimal(request.POST.get('a_cuenta') or '0')
        total = Decimal(request.POST.get('total') or '0')
        resta = total - a_cuenta
        tipo_garantia = request.POST.get('tipo_garantia')
        monto_garantia = request.POST.get('monto_garantia')
        otro_garantia = request.POST.get('otro_garantia')

        #Datos del alquiler
        disfraces = request.POST.getlist("disfraz[]")
        tallas = request.POST.getlist("talla[]")
        generos = request.POST.getlist("genero[]")
        cantidades = request.POST.getlist("cantidad[]")
        precios = request.POST.getlist("precio[]")
        estados = request.POST.getlist("estado[]")
        fechas_entrega = request.POST.getlist("fecha_entrega[]")
        observaciones = request.POST.getlist("observaciones[]")
            
        if monto_garantia == "":
            monto_garantia = None

        if otro_garantia == "":
            otro_garantia = None

        if not (fecha and nombre and total):
            messages.error(request, "Todos los campos obligatorios deben estar llenos ✘")
            return render(request, "inicio.html")
        
        if not disfraces or any(not d for d in disfraces):
            messages.error(request, "Debe registrar al menos un disfraz válido ✘")
            return render(request, "inicio.html")
        
        for i in range(len(disfraces)):
            if not (disfraces[i] and cantidades[i] and precios[i]):
                messages.error(request, f"El disfraz #{i+1} requiere Nombre, Cantidad y Precio ✘")
                return render(request, "inicio.html")

        #Creamos al cliente
        try:
            with transaction.atomic():
                cliente = Cliente.objects.create(
                fecha=fecha,
                nombre=nombre,
                celular=celular,
                a_cuenta=a_cuenta,
                resta=resta,
                total=total,
                tipo_garantia=tipo_garantia,
                monto_garantia=monto_garantia,
                otro_garantia=otro_garantia,
                )

                for i in range(len(disfraces)):
                    Alquiler.objects.create(
                        cliente=cliente,
                        disfraz=disfraces[i],
                        talla=tallas[i] if tallas[i] else "",
                        genero=generos[i] if generos[i] else "",
                        cantidad=cantidades[i],
                        precio=precios[i],
                        estado=estados[i] if estados[i] else None,
                        fecha_entrega=fechas_entrega[i] if fechas_entrega[i] else None,
                        observaciones=observaciones[i]
                    )

            messages.success(request, "Alquiler Guardado ✓")
            return redirect('listar_alquileres')
    
        except Exception as e:
            print(f"Error: {e}")   
            messages.error(request, "Error interno al guardar ✘")
            return render(request, "inicio.html")

    return render(request, "inicio.html")



def listar_alquileres(request):
    alquileres = Cliente.objects.filter(estado='ACTIVO').order_by('-fecha')
    return render(request, 'lista.html', {'alquileres': alquileres})


@require_POST
def cambiar_estado_alquiler(request, id, nuevo_estado):
    cliente = get_object_or_404(Cliente, id=id)
    
    if nuevo_estado in ['DEVUELTO', 'PROBLEMA']:
        cliente.estado = nuevo_estado
        cliente.save()
        
        if nuevo_estado == 'DEVUELTO':
            messages.success(request, f"El alquiler de {cliente.nombre} se marcó como DEVUELTO ✓")
        else:
            messages.warning(request, f"El alquiler de {cliente.nombre} se marcó como NO DEVUELTO ⚠")
            
    return redirect('listar_alquileres')



def detalle_alquiler(request, id):
    alquiler = get_object_or_404(Cliente, id=id)
    alquileres = alquiler.alquileres.all()
    return render(request, 'detalles.html', {
        'alquiler': alquiler,
        'alquileres': alquileres
    })



def editar_alquiler(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    
    if request.method == 'POST':
        try:
            # 1. Retrieve Data
            fecha = request.POST.get('fecha')
            nombre = request.POST.get('nombre')
            celular = request.POST.get('celular')
            
            # Payments
            a_cuenta = Decimal(request.POST.get('a_cuenta') or '0')
            total = Decimal(request.POST.get('total') or '0')
            resta = total - a_cuenta

            
            # Warranty
            tipo_garantia = request.POST.get('tipo_garantia')
            monto = request.POST.get('monto_garantia')
            otro = request.POST.get('otro_garantia')
            
            # Lists
            disfraces = request.POST.getlist("disfraz[]")
            tallas = request.POST.getlist("talla[]")
            generos = request.POST.getlist("genero[]")
            cantidades = request.POST.getlist("cantidad[]")
            precios = request.POST.getlist("precio[]")
            estados = request.POST.getlist("estado[]")
            fechas_entrega = request.POST.getlist("fecha_entrega[]")
            observaciones = request.POST.getlist("observaciones[]")

            # 2. Validation
            if not (fecha and nombre and total):
                messages.error(request, "Nombre y Total son obligatorios ✘")
                return redirect('editar_alquiler', id=id)

            if not disfraces or any(not d for d in disfraces):
                messages.error(request, "Debe haber al menos un disfraz válido ✘")
                return redirect('editar_alquiler', id=id)

            # 3. Save (Atomic)
            with transaction.atomic():
                # Update Client
                cliente.fecha = fecha
                cliente.nombre = nombre
                cliente.celular = celular
                
                cliente.a_cuenta = a_cuenta
                cliente.resta = resta
                cliente.total = total
                
                cliente.tipo_garantia = tipo_garantia if tipo_garantia else None
                if cliente.tipo_garantia == 'garantia':
                    # Si elegiste garantía, guardamos el monto y BORRAMOS 'otros'
                    cliente.monto_garantia = monto if monto else None
                    cliente.otro_garantia = None 

                elif cliente.tipo_garantia == 'otros':
                    # Si elegiste otro documento, guardamos el detalle y BORRAMOS 'monto'
                    cliente.monto_garantia = None
                    cliente.otro_garantia = otro if otro else None

                else:
                    # Si es "-" (None) o "dni", BORRAMOS AMBOS obligatoriamente
                    cliente.monto_garantia = None
                    cliente.otro_garantia = None
                
                cliente.save()

                # Replace Rentals
                cliente.alquileres.all().delete()

                for i in range(len(disfraces)):
                    if disfraces[i]:
                        # SAFE ACCESS LOGIC (Same as registrar_alquiler)
                        talla_val = tallas[i] if i < len(tallas) and tallas[i] else ""
                        genero_val = generos[i] if i < len(generos) and generos[i] else ""
                        
                        estado_val = estados[i] if i < len(estados) and estados[i] else None
                        
                        fecha_val = fechas_entrega[i] if i < len(fechas_entrega) and fechas_entrega[i] else None
                        
                        observacion_val = observaciones[i] if i < len(observaciones) else ""

                        Alquiler.objects.create(
                            cliente=cliente,
                            disfraz=disfraces[i],
                            talla=talla_val,
                            genero=genero_val,
                            cantidad=cantidades[i],
                            precio=precios[i],
                            estado=estado_val,
                            fecha_entrega=fecha_val,
                            observaciones=observacion_val
                        )

            messages.success(request, "Alquiler actualizado correctamente ✓")
            return redirect('listar_alquileres')

        except Exception as e:
            print(f"Error al editar: {e}")
            messages.error(request, "Error al actualizar los datos ✘")
            return redirect('editar_alquiler', id=id)

    alquileres = cliente.alquileres.all()
    fecha_registro_fmt = cliente.fecha.strftime('%Y-%m-%d') if cliente.fecha else ''

    return render(request, 'editar.html', {
        'cliente': cliente,
        'alquileres': alquileres,
        'fecha_registro_fmt': fecha_registro_fmt
    })



def historial_alquileres(request):
    alquileres_devueltos = Cliente.objects.exclude(estado='ACTIVO').order_by('-fecha')
    return render(request, 'historial.html', {'alquileres': alquileres_devueltos})



def reporte_ingresos(request):
    hoy = timezone.now().date()
    hace_30_dias = hoy - timedelta(days=30)


    fecha_inicio = request.GET.get('inicio', hace_30_dias.strftime('%Y-%m-%d'))
    fecha_fin = request.GET.get('fin', hoy.strftime('%Y-%m-%d'))

    clientes_rango = Cliente.objects.filter(fecha__range=[fecha_inicio, fecha_fin])

    kpis = clientes_rango.aggregate(
        ganancia_total=Sum('total'),
        cantidad_total=Count('id')
    )

    ganancia = kpis['ganancia_total'] or 0
    cantidad = kpis['cantidad_total'] or 0
    ticket_promedio = round(ganancia / cantidad, 2) if cantidad > 0 else 0

    tendencia = clientes_rango.values('fecha').annotate(ingreso_diario=Sum('total')).order_by('fecha')
    
    fechas_chart = [item['fecha'].strftime('%d/%m') if item['fecha'] else 'Sin fecha' for item in tendencia]
    ingresos_chart = [float(item['ingreso_diario'] or 0) for item in tendencia]

    garantias = clientes_rango.values('tipo_garantia').annotate(total_tipo=Count('id'))
    
    labels_garantias = [item['tipo_garantia'].upper() if item['tipo_garantia'] else 'SIN GARANTÍA' for item in garantias]
    datos_garantias = [item['total_tipo'] for item in garantias]

    context = {
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
        'ganancia_total': ganancia,
        'cantidad_alquileres': cantidad,
        'ticket_promedio': ticket_promedio,
        
        'fechas_chart': json.dumps(fechas_chart),
        'ingresos_chart': json.dumps(ingresos_chart),
        'labels_garantias': json.dumps(labels_garantias),
        'datos_garantias': json.dumps(datos_garantias),
    }

    return render(request, 'reporte.html', context)