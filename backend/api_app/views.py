import numpy as np
from PIL import Image

from django.db import connection
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Product
from .serializers import SubmitSerializer, ProductSerializer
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

class SubmitAPIView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        serializer = SubmitSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        if not indexer or not getattr(indexer, 'index', None):
            return Response(
                {"error": "FAISS vector matrix index is not loaded on the server."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        try:
            uploaded_image = Image.open(data["image"]).convert('RGB')

            query_vector = clip_service.get_embedding(uploaded_image)
            query_vector_np = np.array([query_vector]).astype('float32')

            distances, indices = indexer.index.search(query_vector_np, 10)
            top_10_faiss_rows = [int(idx) for idx in indices[0]]

            if not top_10_faiss_rows or top_10_faiss_rows[0] == -1:
                return Response([], status=status.HTTP_200_OK)

            with connection.cursor() as cursor:
                query = """
                    SELECT image, label, kids, faiss_index
                    FROM images
                    WHERE faiss_index = ANY(%s);
                """
                cursor.execute(query, (top_10_faiss_rows,))
                columns = [col[0] for col in cursor.description]
                db_rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

            row_to_db_map = {row['faiss_index']: row for row in db_rows}
            sorted_results = []

            for faiss_idx in top_10_faiss_rows:
                if faiss_idx in row_to_db_map:
                    db_item = row_to_db_map[faiss_idx]
                    sorted_results.append({
                        "id": str(db_item['image']),
                        "label": db_item['label'] or "unknown",
                        "kids": db_item['kids']
                    })

            return Response(sorted_results, status=status.HTTP_200_OK)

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

        queryset = Product.objects.prefetch_related("sizes", "colours").order_by("-created_at")[:limit_value]

        payload = []
        for product in queryset:
            payload.append({
                "id": product.id,
                "brand": product.brand,
                "product_name": product.product_name,
                "garment_type": product.garment_type,
                "garment_subtype": product.garment_subtype,
                "gender": product.gender,
                "material": product.material,
                "price_amount": product.price_amount,
                "price_currency": product.price_currency,
                "sale_amount": product.sale_amount,
                "retailer": product.retailer,
                "product_url": product.product_url,
                "image_url": product.image_url,
                "created_at": product.created_at,
                "sizes": [{"size": size.size} for size in product.sizes.all()],
                "colours": [{"name": colour.name, "hex": colour.hex} for colour in product.colours.all()],
            })

        serializer = ProductSerializer(payload, many=True)
        return Response({"count": len(serializer.data), "results": serializer.data}, status=status.HTTP_200_OK)
