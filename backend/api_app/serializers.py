from rest_framework import serializers


class SizeSerializer(serializers.Serializer):
    size = serializers.CharField()


class ColourSerializer(serializers.Serializer):
    name = serializers.CharField()
    hex = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class ProductSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    faiss_index = serializers.IntegerField(required=False, allow_null=True)
    brand = serializers.CharField()
    product_name = serializers.CharField()
    garment_type = serializers.CharField()
    garment_subtype = serializers.CharField(required=False, allow_null=True)
    gender = serializers.CharField()
    material = serializers.CharField()
    price_amount = serializers.FloatField()
    price_currency = serializers.CharField()
    sale_amount = serializers.FloatField(required=False, allow_null=True)
    retailer = serializers.CharField()
    product_url = serializers.URLField()
    image_url = serializers.URLField()
    created_at = serializers.DateTimeField()
    sizes = SizeSerializer(many=True)
    colours = ColourSerializer(many=True)


class SubmitSerializer(serializers.Serializer):
    image = serializers.FileField(required=True)
    clothing_type = serializers.CharField(required=True, allow_blank=False)

    def validate_clothing_type(self, value):
        cleaned_value = value.strip()
        if not cleaned_value:
            raise serializers.ValidationError("Clothing type must be specified.")
        return cleaned_value

    def validate_image(self, value):
        if value.size <= 0:
            raise serializers.ValidationError("Image file cannot be empty.")

        content_type = getattr(value, "content_type", "") or ""
        if not content_type.startswith("image/"):
            raise serializers.ValidationError("Uploaded file must be an image.")

        return value