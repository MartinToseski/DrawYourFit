import re
from pathlib import Path

import numpy as np
from PIL import Image

from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from .images_repository import fetch_images_by_faiss_indices, fetch_images_ranked
from .serializers import SubmitSerializer
from .services.fashion_clip_service import FashionCLIPService

# Attempt to initialize the FashionIndexer (which requires `faiss`). If the
# dependency isn't available in the environment, keep `indexer` as `None`
# so the server can start and return a clear error for requests that need it.
try:
    from vector_search import FashionIndexer
    indexer = FashionIndexer()
    indexer.load_index()
except Exception:
    indexer = None

clip_service = FashionCLIPService()

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def _image_file_url(request, image_id: str) -> str:
    return request.build_absolute_uri(f"/api/images/{image_id}/")


def _serialize_image(row, request) -> dict:
    image_id = str(row["image"])
    label = row.get("label") or ""
    image_url = _image_file_url(request, image_id)

    return {
        "id": image_id,
        "faiss_index": row.get("faiss_index"),
        "label": label,
        "product_name": label,
        "sender_id": row.get("sender_id"),
        "kids": row.get("kids"),
        "brand": "",
        "material": "",
        "garment_type": "",
        "garment_subtype": None,
        "gender": "",
        "price_amount": 0,
        "price_currency": "",
        "sale_amount": None,
        "retailer": "",
        "product_url": "",
        "image_url": image_url,
        "image": image_url,
        "created_at": None,
        "colours": [],
    }


class ImageFileAPIView(APIView):
    def get(self, request, image_id: str):
        if not _UUID_RE.match(image_id):
            raise Http404("Invalid image id")

        folder = Path(settings.IMAGES_MEDIA_ROOT)
        for ext in (".jpg", ".jpeg", ".png"):
            path = folder / f"{image_id}{ext}"
            if path.is_file():
                content_type = "image/png" if ext == ".png" else "image/jpeg"
                return FileResponse(path.open("rb"), content_type=content_type)

        raise Http404("Image file not found")


class SubmitAPIView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        serializer = SubmitSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        try:
            if indexer and getattr(indexer, "index", None):
                uploaded_image = Image.open(data["image"]).convert("RGB")

                query_vector = clip_service.get_embedding(uploaded_image)
                query_vector_np = np.array([query_vector]).astype("float32")

                distances, indices = indexer.index.search(query_vector_np, 10)
                top_10_faiss_rows = [int(idx) for idx in indices[0]]

                if top_10_faiss_rows and top_10_faiss_rows[0] != -1:
                    faiss_to_image = fetch_images_by_faiss_indices(top_10_faiss_rows)

                    sorted_results = []
                    for faiss_idx in top_10_faiss_rows:
                        row = faiss_to_image.get(faiss_idx)
                        if not row:
                            continue
                        sorted_results.append(_serialize_image(row, request))

                    if sorted_results:
                        return Response(sorted_results, status=status.HTTP_200_OK)

                    return Response(
                        {
                            "error": (
                                "FAISS returned matches but no image rows could be resolved. "
                                "Ensure images_compressed files exist, then run: "
                                "poetry run python build_indexes.py --sync-indices"
                            )
                        },
                        status=status.HTTP_503_SERVICE_UNAVAILABLE,
                    )

            return Response(
                {"error": "FAISS index unavailable or returned no matches."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except Exception as e:
            return Response(
                {"error": f"Local database search retrieval error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ProductListAPIView(APIView):
    def get(self, request):
        limit = request.query_params.get("limit", "20")

        try:
            limit_value = max(1, min(int(limit), 100))
        except (TypeError, ValueError):
            limit_value = 20

        rows = fetch_images_ranked(limit_value)
        payload = [_serialize_image(row, request) for row in rows]

        return Response({"count": len(payload), "results": payload}, status=status.HTTP_200_OK)
