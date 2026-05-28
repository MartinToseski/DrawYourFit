import io
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from api_app.serializers import SubmitSerializer


def make_image_file(name="test.jpg", content_type="image/jpeg"):
    img = Image.new("RGB", (10, 10), color="red")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type=content_type)


class SubmitSerializerTests(TestCase):
    def test_missing_image_fails(self):
        s = SubmitSerializer(data={"clothing_type": "T-Shirt", "audience": "Adult"})
        self.assertFalse(s.is_valid())
        self.assertIn("image", s.errors)

    def test_missing_clothing_type_fails(self):
        s = SubmitSerializer(data={"image": make_image_file(), "audience": "Adult"})
        self.assertFalse(s.is_valid())
        self.assertIn("clothing_type", s.errors)

    def test_blank_clothing_type_fails(self):
        s = SubmitSerializer(data={"image": make_image_file(), "clothing_type": "", "audience": "Adult"})
        self.assertFalse(s.is_valid())
        self.assertIn("clothing_type", s.errors)

    def test_whitespace_only_clothing_type_fails(self):
        s = SubmitSerializer(data={"image": make_image_file(), "clothing_type": "   ", "audience": "Adult"})
        self.assertFalse(s.is_valid())
        self.assertIn("clothing_type", s.errors)

    def test_empty_image_fails(self):
        empty = SimpleUploadedFile("empty.jpg", b"", content_type="image/jpeg")
        s = SubmitSerializer(data={"image": empty, "clothing_type": "T-Shirt", "audience": "Adult"})
        self.assertFalse(s.is_valid())
        self.assertIn("image", s.errors)

    def test_non_image_content_type_fails(self):
        pdf = SimpleUploadedFile("doc.pdf", b"fake pdf content", content_type="application/pdf")
        s = SubmitSerializer(data={"image": pdf, "clothing_type": "T-Shirt", "audience": "Adult"})
        self.assertFalse(s.is_valid())
        self.assertIn("image", s.errors)
