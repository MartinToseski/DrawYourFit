from django.contrib import admin

from .models import Product, Size, Colour, EmbeddingMetadata


class SizeInline(admin.TabularInline):
    model = Size
    extra = 0


class ColourInline(admin.TabularInline):
    model = Colour
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "product_name",
        "brand",
        "retailer",
        "garment_type",
        "gender",
        "price_amount",
        "price_currency",
        "created_at",
    )
    list_filter = ("retailer", "garment_type", "gender", "price_currency")
    search_fields = ("product_name", "brand", "retailer", "product_url")
    readonly_fields = ("created_at",)
    inlines = [SizeInline, ColourInline]


@admin.register(EmbeddingMetadata)
class EmbeddingMetadataAdmin(admin.ModelAdmin):
    list_display = ("product", "faiss_index")
    search_fields = ("product__product_name",)