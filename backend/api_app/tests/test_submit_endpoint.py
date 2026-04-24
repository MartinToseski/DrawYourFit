from unittest.mock import patch

from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient


class DummyPipelineResult:
    def model_dump(self, mode="json"):
        return {
            "query": {
                "garment_type": "T-shirt",
                "gender": "Men",
                "size": "M",
            },
            "results": [],
        }


class SubmitEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/submit/"

    @patch("api_app.views.run_pipeline")
    def test_submit_accepts_required_fields_and_calls_pipeline(self, mock_run_pipeline):
        mock_run_pipeline.return_value = DummyPipelineResult()

        image = SimpleUploadedFile(
            "drawing.png",
            b"fake-image-bytes",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": image,
                "clothing_type": "T-shirt",
                "gender": "Men",
                "size": "M",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 200)
        mock_run_pipeline.assert_called_once()
        call_kwargs = mock_run_pipeline.call_args.kwargs
        self.assertEqual(call_kwargs["garment_type"], "T-shirt")
        self.assertEqual(call_kwargs["gender"], "Men")
        self.assertEqual(call_kwargs["size"], "M")
        self.assertTrue(call_kwargs["image_base64"])

    def test_submit_rejects_empty_image(self):
        image = SimpleUploadedFile(
            "empty.png",
            b"",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": image,
                "clothing_type": "T-shirt",
                "gender": "Men",
                "size": "M",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("image", response.data)

    def test_submit_requires_clothing_type(self):
        image = SimpleUploadedFile(
            "drawing.png",
            b"fake-image-bytes",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": image,
                "gender": "Men",
                "size": "M",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("clothing_type", response.data)

    def test_submit_rejects_invalid_gender(self):
        image = SimpleUploadedFile(
            "drawing.png",
            b"fake-image-bytes",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": image,
                "clothing_type": "T-shirt",
                "gender": "Alien",
                "size": "M",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("gender", response.data)

    def test_submit_rejects_invalid_size(self):
        image = SimpleUploadedFile(
            "drawing.png",
            b"fake-image-bytes",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": image,
                "clothing_type": "T-shirt",
                "gender": "Men",
                "size": "HUGE",
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("size", response.data)
