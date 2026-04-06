import pytest
from unittest.mock import MagicMock, patch
from backend_api.ai_client import query_ai

@patch("google.genai.Client")
def test_query_ai_calls_google_correctly(mock_client_class):
    mock_client = mock_client_class.return_value
    mock_response = MagicMock()
    mock_response.text = "raw response text"
    mock_client.models.generate_content.return_value = mock_response

    result = query_ai("test prompt", "YXNkZg==")

    assert result == "raw response text"
    mock_client.models.generate_content.assert_called_once()