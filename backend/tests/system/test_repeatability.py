from django.test import TestCase
from rest_framework.test import APIClient
from tests.system.helpers import load_sketch, get_sketches, infer_clothing_type


class RepeatabilityTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.client = APIClient()
        cls.url = "/api/submit/"


    def test_same_sketch_produces_stable_results(self):
        sketch = get_sketches()[0]
        outputs = []

        for _ in range(5):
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

            outputs.append(response.data)

        first = outputs[0]

        for output in outputs:
            self.assertEqual(
                output,
                first,
            )