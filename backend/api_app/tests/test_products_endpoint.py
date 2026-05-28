from django.test import TestCase
from rest_framework.test import APIClient

from api_app.models import Product, Size, Colour


class ProductsEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/products/"

        self.product = Product.objects.create(
            brand="Demo Brand",
            product_name="Demo Jacket",
            garment_type="jacket",
            garment_subtype=None,
            gender="unisex",
            material="cotton",
            price_amount=89.99,
            price_currency="EUR",
            sale_amount=None,
            retailer="ZARA",
            product_url="https://www.zara.com/product/1",
            image_url="https://example.com/image.jpg",
        )
        Size.objects.create(product=self.product, size="M")
        Size.objects.create(product=self.product, size="L")
        Colour.objects.create(product=self.product, name="Black", hex="#000000")

    def test_products_endpoint_returns_scraped_data(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["product_name"], "Demo Jacket")
        self.assertEqual(response.data["results"][0]["retailer"], "ZARA")
        self.assertEqual(response.data["results"][0]["sizes"][0]["size"], "M")
        self.assertEqual(response.data["results"][0]["colours"][0]["name"], "Black")