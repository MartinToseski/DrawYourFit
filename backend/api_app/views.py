import base64
import json
from pathlib import Path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services.fashion_clip_service import FashionCLIPService
from .models import Product
from .serializers import RunPipelineSerializer, SubmitSerializer, ProductSerializer

clip_service = FashionCLIPService()

class FashionEmbedView(APIView):
    def post(self, request):
        image_base64 = request.data.get('image_base64')

        if not image_base64:
            return Response({"error": "No image_base64 provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            embedding = clip_service.get_embedding(image_base64)

            # Safety check for zero-vectors on certain hardware
            if all(v == 0.0 for v in embedding[:10]):
                return Response({
                    "warning": "Model produced a zero-vector",
                    "embedding": embedding
                }, status=status.HTTP_200_OK)

            return Response({"embedding": embedding}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
class RunPipelineAPIView(APIView):
    def post(self, request):
        serializer = RunPipelineSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        try:
            result = run_pipeline(
                image_base64=data['image_base64'],
                garment_type=data['garment_type'],
                garment_subtype=data.get('garment_subtype'),
                gender=data.get('gender'),
                size=data.get('size'),
            )

            return Response(result.model_dump(mode="json"), status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SubmitAPIView(APIView):
    def post(self, request):
        serializer = SubmitSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        image_bytes = data["image"].read()
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        try:
            result = run_pipeline(
                image_base64=image_base64,
                garment_type=data["clothing_type"],
                gender=data["gender"],
                size=data["size"],
            )

            return Response(result.model_dump(mode="json"), status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(status=status.HTTP_200_OK)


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


class ScrapedResultsView(APIView):
    def get(self, request):
        base = Path(__file__).resolve().parent.parent
        data_file = base / 'data.json'
        if not data_file.exists():
            return Response({"error": "No scraped data found. Run `python manage.py scrape`."}, status=status.HTTP_404_NOT_FOUND)

        try:
            with data_file.open('r', encoding='utf-8') as f:
                data = json.load(f)
            return Response(data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
