import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from api_app.serializers import RunPipelineSerializer, SubmitSerializer

# Helper to create a dummy image
def get_dummy_image(name="test.jpg", content=b"fake-image-data", content_type="image/jpeg"):
    return SimpleUploadedFile(name, content, content_type=content_type)

class TestRunPipelineSerializer:
    def test_valid_data(self):
        data = {
            "image_base64": "base64str",
            "garment_type": "top",
            "garment_subtype": "hoodie",
            "gender": "men",
            "size": "M"
        }
        serializer = RunPipelineSerializer(data=data)
        assert serializer.is_valid()
        assert serializer.validated_data["garment_type"] == "top"

    def test_optional_fields(self):
        data = {
            "image_base64": "base64str",
            "garment_type": "top"
        }
        serializer = RunPipelineSerializer(data=data)
        assert serializer.is_valid()
        assert "garment_subtype" not in serializer.validated_data

    def test_missing_required_fields(self):
        serializer = RunPipelineSerializer(data={"garment_type": "top"})
        assert not serializer.is_valid()
        assert "image_base64" in serializer.errors


class TestSubmitSerializer:
    def test_submit_valid_data_normalization(self):
        image = get_dummy_image()
        data = {
            "image": image,
            "clothing_type": " Jacket ",
            "gender": " women ",
            "size": " m "
        }
        
        serializer = SubmitSerializer(data=data)
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["gender"] == "Women"

    def test_numeric_size_validation(self):
        data = {
            "image": get_dummy_image(),
            "clothing_type": "Pants",
            "gender": "UNISEX",
            "size": "32"
        }
        serializer = SubmitSerializer(data=data)
        assert serializer.is_valid()

    def test_invalid_image_type(self):
        # Providing a text file instead of an image
        bad_image = get_dummy_image(name="test.txt", content_type="text/plain")
        data = {
            "image": bad_image, 
            "clothing_type": "Tee", 
            "gender": "MEN", 
            "size": "L"
        }
        
        serializer = SubmitSerializer(data=data)
        assert not serializer.is_valid()
        assert "image" in serializer.errors
        assert "must be an image" in str(serializer.errors["image"])

    def test_invalid_gender(self):
        data = {
            "image": get_dummy_image(),
            "clothing_type": "Tee", 
            "gender": "ALIEN", 
            "size": "L"
        }
        serializer = SubmitSerializer(data=data)
        
        assert not serializer.is_valid()
        assert "gender" in serializer.errors

    def test_invalid_size_string(self):
        data = {
            "image": get_dummy_image(),
            "clothing_type": "Tee", 
            "gender": "MEN", 
            "size": "HUGE"
        }
        serializer = SubmitSerializer(data=data)
        
        assert not serializer.is_valid()
        assert "size" in serializer.errors