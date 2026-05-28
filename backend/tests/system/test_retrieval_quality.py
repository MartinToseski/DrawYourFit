from django.test import TestCase
from rest_framework.test import APIClient
from tests.system.helpers import get_sketches, load_sketch, infer_clothing_type


class RetrievalQualityTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.client = APIClient()
        cls.url = "/api/submit/"


    def test_system_returns_results_for_real_sketches(self):
        successful = 0

        for sketch in get_sketches():
            response = self.client.post(
                self.url,
                {
                    "image": load_sketch(sketch),
                    "clothing_type":
                        infer_clothing_type(
                            sketch
                        ),
                    "audience":"Adult",
                },
                format="multipart",
            )

            self.assertEqual(
                response.status_code,
                200,
            )

            if len(response.data) > 0:
                successful += 1

        self.assertGreater(
            successful,
            0,
        )


    def test_results_have_expected_schema(self):
        sketch = get_sketches()[0]
        response = self.client.post(
            self.url,
            {
                "image": load_sketch(sketch),
                "clothing_type":
                    infer_clothing_type(
                        sketch
                    ),
                "audience":"Adult",
            },
            format="multipart",
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        if len(response.data) == 0:
            return

        result = response.data[0]

        self.assertIn(
            "id",
            result,
        )

        self.assertIn(
            "label",
            result,
        )

        self.assertIn(
            "kids",
            result,
        )