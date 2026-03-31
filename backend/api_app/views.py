import base64

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .services.pipeline_service import run_pipeline
from .serializers import RunPipelineSerializer, SubmitSerializer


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