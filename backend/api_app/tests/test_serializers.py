import io
import uuid
import datetime
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from api_app.serializers import SubmitSerializer, ProductSerializer, ColourSerializer


def make_image_file(name="test.jpg", content_type="image/jpeg"):
    img = Image.new("RGB", (10, 10), color="red")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type=content_type)


def make_product_data(**overrides):
    data = {
        "id": uuid.uuid4(),
        "brand": "Acme",
        "product_name": "Blue Jacket",
        "garment_type": "jacket",
        "garment_subtype": None,
        "gender": "unisex",
        "material": "cotton",
        "price_amount": 49.99,
        "price_currency": "EUR",
        "sale_amount": None,
        "retailer": "ZARA",
        "product_url": "https://example.com/product/1",
        "image_url": "https://example.com/img.jpg",
        "created_at": datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc),
        "sizes": [{"size": "M"}, {"size": "L"}],
        "colours": [{"name": "Black", "hex": "#000000"}],
    }
    data.update(overrides)
    return data


class SubmitSerializerTests(TestCase):
    def test_valid_data_passes(self):
        s = SubmitSerializer(data={"image": make_image_file(), "clothing_type": "jacket"})
        self.assertTrue(s.is_valid(), s.errors)

    def test_missing_image_fails(self):
        s = SubmitSerializer(data={"clothing_type": "jacket"})
        self.assertFalse(s.is_valid())
        self.assertIn("image", s.errors)

    def test_missing_clothing_type_fails(self):
        s = SubmitSerializer(data={"image": make_image_file()})
        self.assertFalse(s.is_valid())
        self.assertIn("clothing_type", s.errors)

    def test_blank_clothing_type_fails(self):
        s = SubmitSerializer(data={"image": make_image_file(), "clothing_type": ""})
        self.assertFalse(s.is_valid())
        self.assertIn("clothing_type", s.errors)

    def test_whitespace_only_clothing_type_fails(self):
        s = SubmitSerializer(data={"image": make_image_file(), "clothing_type": "   "})
        self.assertFalse(s.is_valid())
        self.assertIn("clothing_type", s.errors)

    def test_clothing_type_whitespace_is_stripped(self):
        s = SubmitSerializer(data={"image": make_image_file(), "clothing_type": "  jacket  "})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["clothing_type"], "jacket")

    def test_empty_image_fails(self):
        empty = SimpleUploadedFile("empty.jpg", b"", content_type="image/jpeg")
        s = SubmitSerializer(data={"image": empty, "clothing_type": "jacket"})
        self.assertFalse(s.is_valid())
        self.assertIn("image", s.errors)

    def test_non_image_content_type_fails(self):
        pdf = SimpleUploadedFile("doc.pdf", b"fake pdf content", content_type="application/pdf")
        s = SubmitSerializer(data={"image": pdf, "clothing_type": "jacket"})
        self.assertFalse(s.is_valid())
        self.assertIn("image", s.errors)


class ProductSerializerTests(TestCase):
    def test_valid_data_serializes(self):
        s = ProductSerializer(data=make_product_data())
        self.assertTrue(s.is_valid(), s.errors)

    def test_optional_null_garment_subtype(self):
        s = ProductSerializer(data=make_product_data(garment_subtype=None))
        self.assertTrue(s.is_valid(), s.errors)

    def test_optional_null_sale_amount(self):
        s = ProductSerializer(data=make_product_data(sale_amount=None))
        self.assertTrue(s.is_valid(), s.errors)

    def test_sizes_and_colours_serialized(self):
        s = ProductSerializer(data=make_product_data())
        s.is_valid()
        self.assertEqual(len(s.validated_data["sizes"]), 2)
        self.assertEqual(len(s.validated_data["colours"]), 1)


class ColourSerializerTests(TestCase):
    def test_valid_colour(self):
        s = ColourSerializer(data={"name": "Red", "hex": "#FF0000"})
        self.assertTrue(s.is_valid(), s.errors)

    def test_null_hex_accepted(self):
        s = ColourSerializer(data={"name": "White", "hex": None})
        self.assertTrue(s.is_valid(), s.errors)

    def test_blank_hex_accepted(self):
        s = ColourSerializer(data={"name": "White", "hex": ""})
        self.assertTrue(s.is_valid(), s.errors)

    def test_missing_hex_accepted(self):
        s = ColourSerializer(data={"name": "White"})
        self.assertTrue(s.is_valid(), s.errors)

    def test_missing_name_fails(self):
        s = ColourSerializer(data={"hex": "#FF0000"})
        self.assertFalse(s.is_valid())
        self.assertIn("name", s.errors)
