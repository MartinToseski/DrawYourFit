import pytest
from unittest.mock import patch, MagicMock
from clothing_app.services import GeminiService

def test_prompt_contains_user_info(valid_clothing_data):
    service = GeminiService()
    prompt = service.build_prompt(valid_clothing_data)

    assert "Forest Green" in prompt
    assert "T-shirt" in prompt
    assert "Medium" in prompt

@patch('google.genai.Client')
def test_gemini_api_returns_formatted_json(mock_client_class, valid_clothing_data, mock_image):
    # Setup Mock
    mock_client = mock_client_class.return_value
    mock_response = MagicMock()
    mock_response.text = '{"items": [{"link": "http://test.com", "price": "10.00"}]}'
    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService()
    result = service.search_similar_items(mock_image, valid_clothing_data)

    # Assertions
    assert "items" in result
    assert result["items"][0]["link"] == "http://test.com"