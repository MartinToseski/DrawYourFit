import pytest
from PIL import Image
import io
# TEST
@pytest.fixture
def valid_clothing_data():
    return {
        "size": "Medium",
        "color": "Forest Green",
        "gender": "Unisex",
        "template": "T-shirt"
    }

@pytest.fixture
def mock_image():
    file = io.BytesIO()
    image = Image.new('RGBA', size=(10, 10), color=(155, 0, 0))
    image.save(file, 'png')
    file.name = 'test_sketch.png'
    file.seek(0)
    return file