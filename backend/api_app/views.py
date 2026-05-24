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

            # Fetch Product rows that map to the FAISS indices. EmbeddingMetadata
            # stores `faiss_index` per product via the `embedding` related_name.
            products_qs = Product.objects.filter(embedding__faiss_index__in=top_10_faiss_rows)
            products_qs = products_qs.prefetch_related('sizes', 'colours')

            # Map faiss_index -> product for ordering by FAISS result order
            faiss_to_product = {}
            for p in products_qs:
                if hasattr(p, 'embedding') and p.embedding and p.embedding.faiss_index is not None:
                    faiss_to_product[p.embedding.faiss_index] = p

            sorted_results = []
            for faiss_idx in top_10_faiss_rows:
                prod = faiss_to_product.get(faiss_idx)
                if not prod:
                    continue
                sorted_results.append({
                    "id": prod.id,
                    "brand": prod.brand,
                    "product_name": prod.product_name,
                    "garment_type": prod.garment_type,
                    "garment_subtype": prod.garment_subtype,
                    "gender": prod.gender,
                    "material": prod.material,
                    "price_amount": prod.price_amount,
                    "price_currency": prod.price_currency,
                    "sale_amount": prod.sale_amount,
                    "retailer": prod.retailer,
                    "product_url": prod.product_url,
                    "image_url": prod.image_url,
                    "created_at": prod.created_at,
                    "sizes": [{"size": s.size} for s in prod.sizes.all()],
                    "colours": [{"name": c.name, "hex": c.hex} for c in prod.colours.all()],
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
