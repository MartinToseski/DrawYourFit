from django.test import TestCase
from rest_framework.test import APIClient
from tests.system.helpers import get_sketches, load_sketch, infer_clothing_type


class EndToEndPipelineTests(TestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.client = APIClient()
        cls.url = "/api/submit/"


    def test_every_sketch_runs_complete_pipeline(self):
        sketches = get_sketches()
        self.assertGreater(
            len(sketches),
            0,
        )

        failures = []

        for sketch in sketches:
            response = self.client.post(
                self.url,
                {
                    "image": load_sketch(sketch),
                    "clothing_type":
                        infer_clothing_type(
                            sketch
                        ),
                    "audience": "Adult",
                    "include_other_categories":
                        False,
                },
                format="multipart",
            )

            if response.status_code != 200:
                failures.append(
                    (
                        sketch,
                        response.status_code,
                        response.data,
                    )
                )

        self.assertEqual(
            failures,
            [],
        )


    def test_every_sketch_returns_list_response(self):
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

            self.assertIsInstance(
                response.data,
                list,
            )