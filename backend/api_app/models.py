import uuid
from django.db import models


class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    brand = models.TextField()
    product_name = models.TextField()

    garment_type = models.TextField()
    garment_subtype = models.TextField(null=True, blank=True)

    gender = models.TextField()
    material = models.TextField()

    price_amount = models.FloatField()
    price_currency = models.TextField()
    sale_amount = models.FloatField(null=True, blank=True)

    retailer = models.TextField()
    product_url = models.URLField(unique=True)
    image_url = models.URLField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["garment_type"]),
            models.Index(fields=["gender"]),
        ]

    def __str__(self):
        return f"{self.product_name} ({self.brand})"


class Size(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="sizes"
    )
    size = models.TextField()

    def __str__(self):
        return f"{self.product.product_name} - {self.size}"


class Colour(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="colours"
    )
    name = models.TextField()
    hex = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.product.product_name} - {self.name}"


class EmbeddingMetadata(models.Model):
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="embedding"
    )
    faiss_index = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.product.product_name} - FAISS idx: {self.faiss_index}"