from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient
from tests.system.helpers import load_failure_sketch


class FailureRecoveryTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.client = APIClient()
        cls.url = "/api/submit/"


    def test_empty_file_rejected(self):
        empty_file = SimpleUploadedFile(
            "empty.png",
            b"",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": empty_file,
                "clothing_type":"T-Shirt",
                "audience":"Adult",
            },
            format="multipart",
        )

        self.assertEqual(
            response.status_code,
            400,
        )


    def test_invalid_file_rejected(self):
        invalid_file = SimpleUploadedFile(
            "invalid.png",
            b"abc",
            content_type="image/png",
        )

        response = self.client.post(
            self.url,
            {
                "image": invalid_file,
                "clothing_type":"T-Shirt",
                "audience":"Adult",
            },
            format="multipart",
        )

        self.assertIn(
            response.status_code,
            [400,500],
        )


    def test_blank_sketch_behavior(self):
        response = self.client.post(
            self.url,
            {
                "image": load_failure_sketch("blank-test_white.png"),
                "clothing_type":"T-Shirt",
                "audience":"Adult",
            },
            format="multipart",
        )

        self.assertIn(
            response.status_code,
            [200, 400, 422,],
        )