from django.contrib import admin
from .models import Categoria, DisfrazCatalogo, VarianteDisfraz


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'orden', 'activo_en_web')
    list_editable = ('orden', 'activo_en_web')


class VarianteInline(admin.TabularInline):
    model = VarianteDisfraz
    extra = 3
    fields = ('talla', 'color_o_estilo', 'genero', 'stock_total', 'precio_especial', 'ver_disponible')
    readonly_fields = ('ver_disponible',)

    @admin.display(description="Disponible ahora")
    def ver_disponible(self, obj):
        return obj.stock_disponible if obj.pk else "-"


@admin.register(DisfrazCatalogo)
class DisfrazCatalogoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio_base', 'activo_en_web')
    list_filter = ('categoria', 'activo_en_web')
    search_fields = ('nombre',)
    inlines = [VarianteInline]
