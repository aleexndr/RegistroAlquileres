from django.db import models
from django.db.models import Q, Sum
from django.utils import timezone


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)  # Ej: Túnicas, Animalitos, Danzas, Superhéroes, Navidad
    activo_en_web = models.BooleanField(default=True, verbose_name="Visible en catálogo web")
    orden = models.PositiveIntegerField(default=0, help_text="Orden en que aparece en la web")

    def __str__(self):
        return self.nombre

    class Meta:
        db_table = "catalogo_categorias"
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['orden', 'nombre']


class DisfrazCatalogo(models.Model):
    nombre = models.CharField(max_length=150, verbose_name="Nombre del disfraz")
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='disfraces'
    )
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción / Incluye")
    precio_base = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio base (S/)")
    imagen = models.ImageField(upload_to='disfraces/', null=True, blank=True)
    activo_en_web = models.BooleanField(default=True, verbose_name="Visible en catálogo web")
    creado_en = models.DateTimeField(auto_now_add=True)

    @property
    def es_talla_unica(self):
        variantes = self.variantes.all()
        return variantes.count() == 1 and variantes.first().talla == "U"

    def __str__(self):
        return f"{self.nombre} ({self.categoria.nombre})"

    class Meta:
        db_table = "catalogo_disfraces"
        verbose_name = "Disfraz"
        verbose_name_plural = "Disfraces"
        ordering = ['categoria', 'nombre']


class VarianteDisfraz(models.Model):
    TALLAS = [
        ("U", "Estándar / Sin talla"),
        ("2", "2"), ("4", "4"), ("6", "6"), ("8", "8"),
        ("10", "10"), ("12", "12"), ("14", "14"), ("16", "16"),
        ("Adulto", "Adulto"),
        ("S", "S"), ("M", "M"), ("L", "L"), ("XL", "XL"),
    ]

    GENEROS = [
        ("Unisex", "Unisex"),
        ("Hombre", "Hombre"),
        ("Mujer", "Mujer"),
    ]

    disfraz = models.ForeignKey(
        DisfrazCatalogo,
        on_delete=models.CASCADE,
        related_name='variantes'
    )
    talla = models.CharField(max_length=10, choices=TALLAS, default="U")
    color_o_estilo = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Ej: Blanco, Azul, Con músculos, Clásico (opcional)"
    )
    genero = models.CharField(max_length=10, choices=GENEROS, default="Unisex")
    stock_total = models.PositiveIntegerField(default=0, verbose_name="Stock físico total")
    precio_especial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Opcional: llenar solo si esta talla/variante tiene otro precio"
    )

    @property
    def precio_final(self):
        return self.precio_especial if self.precio_especial is not None else self.disfraz.precio_base

    @property
    def stock_ocupado(self):
        ahora = timezone.now()
        ocupados = self.alquileres.filter(
            Q(cliente__estado='ACTIVO') |
            Q(cliente__estado='PRE_RESERVADO', cliente__expira_en__gt=ahora)
        ).aggregate(total=Sum('cantidad'))['total']
        return ocupados or 0

    @property
    def stock_disponible(self):
        return max(self.stock_total - self.stock_ocupado, 0)

    def __str__(self):
        partes = [self.disfraz.nombre]
        if self.color_o_estilo:
            partes.append(self.color_o_estilo)
        if self.talla != "U":
            partes.append(f"Talla {self.talla}")
        if self.genero != "Unisex":
            partes.append(self.genero)
        return " - ".join(partes)

    class Meta:
        db_table = "catalogo_variantes"
        verbose_name = "Variante"
        verbose_name_plural = "Variantes"
        unique_together = ('disfraz', 'talla', 'color_o_estilo', 'genero')
