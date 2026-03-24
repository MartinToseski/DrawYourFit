from rest_framework import serializers

class RunPipelineSerializer(serializers.Serializer):
    image_base64 = serializers.CharField()
    garment_type = serializers.CharField()
    garment_subtype = serializers.CharField(required=False, allow_null=True)
    gender = serializers.CharField(required=False, allow_null=True)
    size = serializers.CharField(required=False, allow_null=True)