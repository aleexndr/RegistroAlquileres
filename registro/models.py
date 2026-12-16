from django.db import models

# Create your models here.

class Cliente(models.Model):
    fecha = models.DateField(null=True, blank=True, verbose_name="Fecha de registro")
    nombre = models.CharField(max_length=255, verbose_name="Nombre del cliente")
    celular = models.CharField(max_length=15, null=True, blank=True)
    # direccion = models.CharField(max_length=255, null=True, blank=True)

    a_cuenta = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="A cuenta")
    resta = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Resta por pagar")
    total = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Total")

    tipo_garantia = models.CharField(
        max_length=20,
        choices=[("dni", "DNI"), ("garantia", "Garantía monetaria"), ("otros", "Otros")],
        null=True,
        blank=True
    )

    ESTADOS = [
        ('ACTIVO', 'Alquiler Activo'),      
        ('DEVUELTO', 'Devuelto Bien'),      
        ('PROBLEMA', 'No Devuelto / Dañado')
    ]
    estado = models.CharField(max_length=20, choices=ESTADOS, default='ACTIVO')

    monto_garantia = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    otro_garantia = models.CharField(max_length=255, null=True, blank=True)
    # devuelto = models.BooleanField(default=False, verbose_name="¿Alquiler Concluido?")

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = "clientes"


class Alquiler(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="alquileres")
    #fecha = models.DateField(null=True, blank=True, verbose_name="Fecha de registro")
    disfraz = models.CharField(max_length=255, null=True, blank=True)

    talla = models.CharField(
        max_length=5,
        choices=[
            ("2", "2"), ("4", "4"), ("6", "6"), ("8", "8"),
            ("10", "10"), ("12", "12"), ("14", "14"), ("16", "16"),
            ("S", "S"), ("M", "M"), ("L", "L")
        ],
        null=True,
        blank=True
    )

    genero = models.CharField(
        max_length=10,
        choices=[("Hombre", "Hombre"), ("Mujer", "Mujer")],
        null=True,
        blank=True
    )

    estado = models.CharField(
        max_length=1,
        choices=[("S", "Separado"), ("E", "Entregado")],
        null=True,
        blank=True,
        verbose_name="Estado del alquiler"
    )

    cantidad = models.PositiveIntegerField(default=1)
    precio = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Precio del alquiler")
    fecha_entrega = models.DateField(null=True, blank=True, verbose_name="Fecha de entrega")
    observaciones = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.disfraz} ({self.cliente.nombre})"

    class Meta:
        db_table = "alquileres"

