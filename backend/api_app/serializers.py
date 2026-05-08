from rest_framework import serializers


class SizeSerializer(serializers.Serializer):
    size = serializers.CharField()


class ColourSerializer(serializers.Serializer):
    name = serializers.CharField()
    hex = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class ProductSerializer(serializers.Serializer):
    id = serializers.UUIDField()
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


class RunPipelineSerializer(serializers.Serializer):
    image_base64 = serializers.CharField()
    garment_type = serializers.CharField()
    garment_subtype = serializers.CharField(required=False, allow_null=True)
    gender = serializers.CharField(required=False, allow_null=True)
    size = serializers.CharField(required=False, allow_null=True)


class SubmitSerializer(serializers.Serializer):
    ALLOWED_GENDERS = {"MEN", "WOMEN", "UNISEX", "KIDS"}
    ALLOWED_LETTER_SIZES = {"XS", "S", "M", "L", "XL", "XXL"}

    image = serializers.FileField(required=True)
    clothing_type = serializers.CharField(required=True, allow_blank=False)
    gender = serializers.CharField(required=True, allow_blank=False)
    size = serializers.CharField(required=True, allow_blank=False)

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

    def validate_gender(self, value):
        normalized_gender = value.strip().upper()
        if normalized_gender not in self.ALLOWED_GENDERS:
            raise serializers.ValidationError(
                "Invalid gender. Allowed values: Men, Women, Unisex, Kids."
            )
        return normalized_gender.capitalize() if normalized_gender != "UNISEX" else "Unisex"

    def validate_size(self, value):
        normalized_size = value.strip().upper()
        if not normalized_size:
            raise serializers.ValidationError("Size must be specified.")

        if normalized_size in self.ALLOWED_LETTER_SIZES:
            return normalized_size

        if normalized_size.isdigit():
            return normalized_size

        raise serializers.ValidationError(
            "Invalid size. Allowed values: XS, S, M, L, XL, XXL, or a numeric size."
        )