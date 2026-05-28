import uuid
from django.test import TestCase
from rest_framework.test import APIClient
from api_app.models import Product, Size, Colour


def make_product(n=0, **kwargs):
    defaults = dict(
        brand="Brand",
        product_name=f"Product {n}",
        garment_type="jacket",
        gender="unisex",
        material="cotton",
        price_amount=50.0,
        price_currency="EUR",
        retailer="ZARA",
        product_url=f"https://example.com/product/{uuid.uuid4()}",
        image_url="https://example.com/img.jpg",
    )
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


class ProductsEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/products/"

        self.product = make_product(
            n=1,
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
        sizes = response.data["results"][0]["sizes"]
        self.assertIn({"size": "M"}, sizes)
        self.assertEqual(response.data["results"][0]["colours"][0]["name"], "Black")

    def test_response_has_count_and_results_keys(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("count", response.data)
        self.assertIn("results", response.data)

    def test_empty_db_returns_zero_count(self):
        Product.objects.all().delete()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

    def test_default_limit_is_20(self):
        Product.objects.all().delete()
        for i in range(25):
            make_product(n=i)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 20)

    def test_custom_limit_param(self):
        Product.objects.all().delete()
        for i in range(10):
            make_product(n=i)
        response = self.client.get(self.url, {"limit": "5"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 5)

    def test_limit_clamped_at_100(self):
        Product.objects.all().delete()
        for i in range(110):
            make_product(n=i)
        response = self.client.get(self.url, {"limit": "200"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 100)

    def test_limit_zero_clamped_to_1(self):
        response = self.client.get(self.url, {"limit": "0"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_invalid_limit_defaults_to_20(self):
        Product.objects.all().delete()
        for i in range(25):
            make_product(n=i)
        response = self.client.get(self.url, {"limit": "abc"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 20)

    def test_product_fields_present_in_response(self):
        response = self.client.get(self.url)
        result = response.data["results"][0]
        expected_fields = {
            "id", "brand", "product_name", "garment_type", "garment_subtype",
            "gender", "material", "price_amount", "price_currency", "sale_amount",
            "retailer", "product_url", "image_url", "created_at", "sizes", "colours",
        }
        self.assertEqual(set(result.keys()), expected_fields)

    def test_sizes_and_colours_nested_correctly(self):
        response = self.client.get(self.url)
        result = response.data["results"][0]
        self.assertIsInstance(result["sizes"], list)
        self.assertIsInstance(result["colours"], list)
        self.assertIn("size", result["sizes"][0])
        self.assertIn("name", result["colours"][0])
        self.assertIn("hex", result["colours"][0])
