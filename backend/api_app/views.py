import numpy as np
from PIL import Image

from django.db import connection
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Product
from .serializers import SubmitSerializer
from vector_search import FashionIndexer
from .services.fashion_clip_service import FashionCLIPService

from collections import defaultdict

indexer = FashionIndexer()
indexer.load_index()

CATEGORY_MAPPING = {
    "T-Shirt": [
        "T-Shirt",
        "Top",
        "Undershirt",
    ],

    "Shirt": [
        "Shirt",
        "Polo",
        "Blouse",
    ],

    "Long Sleeve": [
        "Longsleeve",
        "Outwear",
        "Blazer",
    ],

    "Sweater": [
        "Hoodie",
    ],

    "Pants": [
        "Pants",
        "Shorts",
    ],

    "Dress": [
        "Dress",
    ],

    "Other": [
        "Skirt",
        "Hat",
        "Shoes",
        "Body",
        "Other",
    ],

    "Not Sure": [
        "Not sure",
        "Skip",
    ],
}

OPTIONAL_OTHER_CATEGORIES = [
    "Other",
    "Not sure",
    "Skip",
    "Skirt",
    "Hat",
    "Shoes",
    "Body",
]

clip_service = FashionCLIPService()

class SubmitAPIView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        print("\n=== NEW SUBMIT REQUEST ===")
        serializer = SubmitSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        print("1. Serializer validation passed")

        if not indexer.index:
            return Response(
                {"error": "FAISS vector matrix index is not loaded on the server."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        try:
            print("2. Loading uploaded image...")
            uploaded_image = Image.open(data["image"]).convert('RGB')

            print("3. Generating CLIP embedding...")
            query_vector = clip_service.get_embedding(uploaded_image)
            print("4. Embedding generated")
            query_vector_np = np.array([query_vector]).astype('float32')

            print("5. Searching FAISS index...")
            distances, indices = indexer.index.search(query_vector_np, 10)
            print("6. FAISS search complete")
            top_10_faiss_rows = [int(idx) for idx in indices[0]]

            if not top_10_faiss_rows or top_10_faiss_rows[0] == -1:
                return Response([], status=status.HTTP_200_OK)

            print("7. Querying PostgreSQL...")
            with connection.cursor() as cursor:
                query = """
                    SELECT image, label, kids, faiss_index
                    FROM images
                    WHERE faiss_index = ANY(%s);
                """

                mapped_categories = CATEGORY_MAPPING.get(
                    data["clothing_type"],
                    []
                ).copy()

                if data.get("include_other_categories"):
                    mapped_categories.extend(
                        OPTIONAL_OTHER_CATEGORIES
                    )

                is_kids = (
                        data.get("audience") == "Child"
                )

                cursor.execute(
                    """
                    SELECT
                        image,
                        label,
                        kids,
                        faiss_index
                    FROM images
                    WHERE faiss_index = ANY(%s)
                    AND label = ANY(%s)
                    AND kids = %s
                    """,
                    [
                        top_10_faiss_rows,
                        mapped_categories,
                        is_kids,
                    ]
                )
                columns = [col[0] for col in cursor.description]
                db_rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

            row_to_db_map = {row['faiss_index']: row for row in db_rows}
            sorted_results = []

            for rank, faiss_idx in enumerate(top_10_faiss_rows):
                if faiss_idx in row_to_db_map:
                    db_item = row_to_db_map[faiss_idx]
                    sorted_results.append({
                        "id": str(db_item['image']),
                        "label": db_item['label'] or "unknown",
                        "kids": db_item['kids'],
                        "image_url": f"http://localhost:8000/images_compressed/{db_item['image']}.jpg",
                        "score": float(distances[0][rank])
                    })

            print(f"8. Returning {len(sorted_results)} results")
            print("=== REQUEST COMPLETE ===\n")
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
