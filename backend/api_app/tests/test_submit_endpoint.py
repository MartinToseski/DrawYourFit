from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from api_app.models import Product, Size, Colour


class SubmitEndpointFallbackTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/submit/"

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
        Colour.objects.create(product=self.product, name="Black", hex="#000000")

    def test_submit_endpoint_returns_database_results_when_faiss_is_unavailable(self):
        uploaded_image = SimpleUploadedFile(
            "drawing.jpg",
            b"fake-image-bytes",
            content_type="image/jpeg",
        )

        with patch("api_app.views.indexer", None):
            response = self.client.post(
                self.url,
                data={
                    "image": uploaded_image,
                    "clothing_type": "T-Shirt",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["product_name"], "Demo Jacket")