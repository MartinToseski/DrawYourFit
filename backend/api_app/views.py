from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services.fashion_clip_service import FashionCLIPService

clip_service = FashionCLIPService()
class FashionEmbedView(APIView):
    def post(self, request):
        image_base64 = request.data.get('image_base64')

        if not image_base64:
            return Response({"error": "No image_base64 provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            embedding = clip_service.get_embedding(image_base64)

            if all(v == 0.0 for v in embedding[:10]):
                return Response({
                    "warning": "Model produced a zero-vector",
                    "embedding": embedding
                }, status=status.HTTP_200_OK)

            return Response({"embedding": embedding}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)