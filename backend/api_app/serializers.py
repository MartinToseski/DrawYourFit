from rest_framework import serializers


class SubmitSerializer(serializers.Serializer):
    image = serializers.ImageField()

    clothing_type = serializers.ChoiceField(
        choices=[
            "T-Shirt",
            "Shirt",
            "Long Sleeve",
            "Sweater",
            "Pants",
            "Dress",
        ]
    )

    audience = serializers.ChoiceField(
        choices=[
            "Adult",
            "Child"
        ]
    )

    include_other_categories = serializers.BooleanField(
        required=False,
        default=False,
    )