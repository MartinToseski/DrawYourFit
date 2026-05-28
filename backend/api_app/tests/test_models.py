import uuid
from django.test import TestCase
from api_app.models import Product, Size, Colour, EmbeddingMetadata


def make_product(**kwargs):
    defaults = dict(
        brand="Brand",
        product_name="Jacket",
        garment_type="jacket",
        gender="unisex",
        material="cotton",
        price_amount=50.0,
        price_currency="EUR",
        retailer="ZARA",
        product_url=f"https://example.com/{uuid.uuid4()}",
        image_url="https://example.com/img.jpg",
    )
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


class ProductModelTests(TestCase):
    def test_str(self):
        p = make_product(product_name="Blue Jacket", brand="Acme")
        self.assertEqual(str(p), "Blue Jacket (Acme)")

    def test_optional_nulls_accepted(self):
        p = make_product(garment_subtype=None, sale_amount=None)
        self.assertIsNone(p.garment_subtype)
        self.assertIsNone(p.sale_amount)

    def test_uuid_primary_key(self):
        p = make_product()
        self.assertIsInstance(p.id, uuid.UUID)


class SizeModelTests(TestCase):
    def setUp(self):
        self.product = make_product()

    def test_str(self):
        s = Size.objects.create(product=self.product, size="M")
        self.assertEqual(str(s), f"{self.product.product_name} - M")

    def test_cascades_on_product_delete(self):
        Size.objects.create(product=self.product, size="L")
        self.product.delete()
        self.assertEqual(Size.objects.count(), 0)


class ColourModelTests(TestCase):
    def setUp(self):
        self.product = make_product()

    def test_str(self):
        c = Colour.objects.create(product=self.product, name="Red", hex="#FF0000")
        self.assertEqual(str(c), f"{self.product.product_name} - Red")

    def test_null_hex_accepted(self):
        c = Colour.objects.create(product=self.product, name="White", hex=None)
        self.assertIsNone(c.hex)

    def test_cascades_on_product_delete(self):
        Colour.objects.create(product=self.product, name="Black", hex="#000000")
        self.product.delete()
        self.assertEqual(Colour.objects.count(), 0)


class EmbeddingMetadataModelTests(TestCase):
    def setUp(self):
        self.product = make_product()

    def test_str(self):
        em = EmbeddingMetadata.objects.create(product=self.product, faiss_index=42)
        self.assertEqual(str(em), f"{self.product.product_name} - FAISS idx: 42")

    def test_null_faiss_index_accepted(self):
        em = EmbeddingMetadata.objects.create(product=self.product, faiss_index=None)
        self.assertIsNone(em.faiss_index)

    def test_cascades_on_product_delete(self):
        EmbeddingMetadata.objects.create(product=self.product, faiss_index=0)
        self.product.delete()
        self.assertEqual(EmbeddingMetadata.objects.count(), 0)
