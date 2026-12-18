from decimal import Decimal
from django.core.management.base import BaseCommand
from catalogo.models import Categoria, DisfrazCatalogo, VarianteDisfraz


class Command(BaseCommand):
    help = "Carga inicial de inventario de Túnicas y Cabezas de Animalitos"

    def handle(self, *args, **options):
        # Ajusta estos precios base a los que cobras en tienda
        PRECIO_TUNICA = Decimal("18.00")
        PRECIO_ANIMAL = Decimal("20.00")

        # 1. Categorías
        cat_tunicas, _ = Categoria.objects.get_or_create(
            nombre="Túnicas",
            defaults={"orden": 1, "activo_en_web": True},
        )
        cat_animales, _ = Categoria.objects.get_or_create(
            nombre="Cabezas de Animalitos",
            defaults={"orden": 2, "activo_en_web": True},
        )

        # 2. Túnicas (Color -> {Talla: stock})
        disfraz_tunica, _ = DisfrazCatalogo.objects.get_or_create(
            nombre="Túnica",
            categoria=cat_tunicas,
            defaults={
                "precio_base": PRECIO_TUNICA,
                "descripcion": "Túnica de color disponible en tallas de niño y adulto.",
                "activo_en_web": True,
            },
        )

        matriz_tunicas = {
            "Rojo":       {"4": 2, "6": 1},
            "Azul":       {"4": 4, "6": 9, "8": 9, "10": 4, "12": 7, "14": 4, "16": 5, "Adulto": 2},
            "Amarillo":   {"6": 2, "8": 1, "10": 1, "14": 1},
            "Verde":      {"4": 1, "8": 1, "12": 1},
            "Anaranjado": {"4": 1, "16": 1},
            "Marrón":     {"4": 6, "6": 5, "8": 4, "10": 1, "12": 7, "14": 2, "16": 3, "Adulto": 2},
            "Blanco":     {"4": 12, "6": 13, "8": 14, "10": 10, "12": 5, "14": 5, "16": 3, "Adulto": 5},
            "Celeste":    {"4": 3, "6": 2, "8": 3, "12": 1, "14": 1, "16": 3},
            "Turquesa":   {"4": 1, "6": 2, "8": 2, "10": 1, "14": 2, "16": 2, "Adulto": 2},
            "Rosado":     {"4": 7, "6": 11, "8": 2, "10": 2, "12": 3, "14": 2, "16": 3},
            "Guinda":     {"4": 3, "6": 2, "8": 1, "10": 1, "Adulto": 3},
            "Morado":     {"4": 4, "6": 2, "8": 1},
            "Dorado":     {"4": 2, "6": 4, "8": 2, "10": 4, "16": 2, "Adulto": 2},
            "Lila":       {"4": 2, "6": 4, "10": 3, "14": 1, "16": 3},
            "Nude":       {"6": 1, "10": 2},
            "Negro":      {"8": 2, "12": 1, "14": 1, "16": 3, "Adulto": 2},
            "Plateado":   {"8": 3},
            "Fucsia":     {"4": 2, "8": 1, "10": 3, "14": 2, "16": 1},
            "Púrpura":    {"4": 1, "6": 2, "10": 1, "Adulto": 1},
        }

        total_tunicas = 0
        variantes_tunicas = 0
        for color, tallas in matriz_tunicas.items():
            for talla, stock in tallas.items():
                VarianteDisfraz.objects.update_or_create(
                    disfraz=disfraz_tunica,
                    talla=talla,
                    color_o_estilo=color,
                    genero="Unisex",
                    defaults={"stock_total": stock},
                )
                total_tunicas += stock
                variantes_tunicas += 1

        # 3. Cabezas de Animalitos (Nombre -> stock, talla única "U")
        # Agrega aquí a Jirafa y cualquier otro animal que haya quedado debajo en tu Excel
        lista_animales = {
            "Pato amarillo": 28,
            "Pato negro": 2,
            "Pato blanco": 1,
            "Pollito": 24,
            "Conejo gris": 8,
            "Conejo blanco": 14,
            "Conejo rosado": 2,
            "Tortuga": 5,
            "Oveja": 19,
            "Perro": 12,
            "Perro dálmata": 1,
            "Lobo": 7,
            "Lobo blanco": 2,
            "Chancho": 18,
            "Ratón gris": 5,
            "Ratón blanco": 1,
            "León": 8,
            "Tigre": 4,
            "Sapo": 5,
            "Rana": 13,
            "Toro": 5,
            "Pulpo": 3,
            "Cangrejo": 2,
            "Tiburón azul": 1,
            "Tiburón": 2,
            "Zebra": 3,
            # "Jirafa": 2,
        }

        total_animales = 0
        for nombre, stock in lista_animales.items():
            disfraz_animal, _ = DisfrazCatalogo.objects.get_or_create(
                nombre=nombre,
                categoria=cat_animales,
                defaults={
                    "precio_base": PRECIO_ANIMAL,
                    "activo_en_web": True,
                },
            )
            VarianteDisfraz.objects.update_or_create(
                disfraz=disfraz_animal,
                talla="U",
                color_o_estilo="",
                genero="Unisex",
                defaults={"stock_total": stock},
            )
            total_animales += stock

        self.stdout.write(
            self.style.SUCCESS(
                f"Carga lista: {variantes_tunicas} variantes de túnicas ({total_tunicas} unidades) "
                f"y {len(lista_animales)} tipos de animalitos ({total_animales} unidades)."
            )
        )
