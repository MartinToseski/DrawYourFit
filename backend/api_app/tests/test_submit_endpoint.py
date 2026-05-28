import io
import uuid
import numpy as np
from django.test import TestCase
from rest_framework.test import APIClient
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch, MagicMock
from PIL import Image


def make_image_bytes():
    img = Image.new("RGB", (50, 50), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def make_image_file(content_type="image/jpeg"):
    return SimpleUploadedFile("test.jpg", make_image_bytes(), content_type=content_type)


def mock_faiss_index(indices, distances=None):
    if distances is None:
        distances = [[0.9] * len(indices[0])]
    mock = MagicMock()
    mock.search.return_value = (
        np.array(distances, dtype="float32"),
        np.array(indices, dtype="int64"),
    )
    return mock


def mock_db_cursor(rows, columns=("image", "label", "kids", "faiss_index")):
    cursor = MagicMock()
    cursor.__enter__ = MagicMock(return_value=cursor)
    cursor.__exit__ = MagicMock(return_value=False)
    cursor.description = [(col,) for col in columns]
    cursor.fetchall.return_value = rows
    return cursor


class SubmitValidationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/submit/"

    def test_missing_image_returns_400(self):
        response = self.client.post(self.url, {"clothing_type": "jacket"}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("image", response.data)

    def test_missing_clothing_type_returns_400(self):
        response = self.client.post(self.url, {"image": make_image_file()}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("clothing_type", response.data)

    def test_whitespace_clothing_type_returns_400(self):
        response = self.client.post(
            self.url,
            {"image": make_image_file(), "clothing_type": "   "},
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)

    def test_non_image_file_returns_400(self):
        pdf = SimpleUploadedFile("doc.pdf", b"fake content", content_type="application/pdf")
        response = self.client.post(
            self.url, {"image": pdf, "clothing_type": "jacket"}, format="multipart"
        )
        self.assertEqual(response.status_code, 400)


class SubmitLogicTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/submit/"

    def test_faiss_index_not_loaded_returns_500(self):
        with patch("api_app.views.indexer") as mock_indexer:
            mock_indexer.index = None
            response = self.client.post(
                self.url,
                {"image": make_image_file(), "clothing_type": "jacket"},
                format="multipart",
            )
        self.assertEqual(response.status_code, 500)
        self.assertIn("error", response.data)

    def test_all_negative_faiss_indices_returns_empty_list(self):
        with patch("api_app.views.indexer") as mock_indexer, \
             patch("api_app.views.clip_service") as mock_clip:
            mock_indexer.index = mock_faiss_index([[-1, -1]])
            mock_clip.get_embedding.return_value = [0.1] * 512
            response = self.client.post(
                self.url,
                {"image": make_image_file(), "clothing_type": "jacket"},
                format="multipart",
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_valid_request_returns_matched_results(self):
        img_uuid = uuid.uuid4()
        db_rows = [(img_uuid, "Jacket", False, 0)]

        with patch("api_app.views.indexer") as mock_indexer, \
             patch("api_app.views.clip_service") as mock_clip, \
             patch("api_app.views.connection") as mock_conn:
            mock_indexer.index = mock_faiss_index([[0, 1]])
            mock_clip.get_embedding.return_value = [0.1] * 512
            mock_conn.cursor.return_value = mock_db_cursor(db_rows)

            response = self.client.post(
                self.url,
                {"image": make_image_file(), "clothing_type": "jacket"},
                format="multipart",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], str(img_uuid))
        self.assertEqual(response.data[0]["label"], "Jacket")
        self.assertFalse(response.data[0]["kids"])

    def test_null_label_falls_back_to_unknown(self):
        img_uuid = uuid.uuid4()
        db_rows = [(img_uuid, None, False, 0)]

        with patch("api_app.views.indexer") as mock_indexer, \
             patch("api_app.views.clip_service") as mock_clip, \
             patch("api_app.views.connection") as mock_conn:
            mock_indexer.index = mock_faiss_index([[0]])
            mock_clip.get_embedding.return_value = [0.1] * 512
            mock_conn.cursor.return_value = mock_db_cursor(db_rows)

            response = self.client.post(
                self.url,
                {"image": make_image_file(), "clothing_type": "jacket"},
                format="multipart",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["label"], "unknown")

    def test_results_ordered_by_faiss_rank(self):
        uuid_a, uuid_b = uuid.uuid4(), uuid.uuid4()
        db_rows = [(uuid_b, "Shirt", False, 1), (uuid_a, "Jacket", False, 0)]

        with patch("api_app.views.indexer") as mock_indexer, \
             patch("api_app.views.clip_service") as mock_clip, \
             patch("api_app.views.connection") as mock_conn:
            mock_indexer.index = mock_faiss_index([[0, 1]], distances=[[0.95, 0.80]])
            mock_clip.get_embedding.return_value = [0.1] * 512
            mock_conn.cursor.return_value = mock_db_cursor(db_rows)

            response = self.client.post(
                self.url,
                {"image": make_image_file(), "clothing_type": "jacket"},
                format="multipart",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["id"], str(uuid_a))
        self.assertEqual(response.data[1]["id"], str(uuid_b))

    def test_db_error_returns_500(self):
        with patch("api_app.views.indexer") as mock_indexer, \
             patch("api_app.views.clip_service") as mock_clip, \
             patch("api_app.views.connection") as mock_conn:
            mock_indexer.index = mock_faiss_index([[0]])
            mock_clip.get_embedding.return_value = [0.1] * 512
            mock_conn.cursor.side_effect = Exception("DB connection lost")

            response = self.client.post(
                self.url,
                {"image": make_image_file(), "clothing_type": "jacket"},
                format="multipart",
            )

        self.assertEqual(response.status_code, 500)
        self.assertIn("error", response.data)
