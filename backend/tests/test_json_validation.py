import pytest
import json
from backend_api.json_validator import validate_response
from backend_api.models import SearchResponse

def test_validate_response_cleans_markdown():
    raw_text = """
    ```json
    {
      "query_summary": {
        "garment_type": "T-shirt",
        "detected_style_tags": ["minimalist"],
        "detected_colours": ["#000000"]
      },
      "results": [],
      "total_results": 0
    }
    ```
    """
    result = validate_response(raw_text)

    assert isinstance(result, SearchResponse)
    assert result.query_summary.garment_type == "T-shirt"
    assert result.total_results == 0

def test_validate_response_filters_low_scores(mocker):
    # check_url is mocked to always return to check only the score filtering logic
    mocker.patch("backend_api.json_validator.check_url", return_value=True)

    raw_data = {
      "query_summary": {
        "garment_type": "T-shirt",
        "detected_style_tags": [],
        "detected_colours": []
      },
      "results": [
        {
          "id": "good_match",
          "brand": "Brand A",
          "product_name": "Nice Shirt",
          "garment_type": "T-shirt",
          "gender": "Unisex",
          "material": "Cotton",
          "available_sizes": ["M", "L"],
          "available_colours": [{"name": "White", "hex": "#FFFFFF"}],
          "price": {"currency": "USD", "amount": 25.0},
          "product_url": "https://store.com/p1",
          "image_url": "https://store.com/i1.png",
          "retailer": "Store A",
          "match_score": 0.95,
          "match_reasons": ["Perfect color"]
        },
        {
          "id": "bad_match",
          "brand": "Brand B",
          "product_name": "Wrong Shirt",
          "garment_type": "T-shirt",
          "gender": "Unisex",
          "material": "Polyester",
          "available_sizes": ["S"],
          "available_colours": [],
          "price": {"currency": "USD", "amount": 15.0},
          "product_url": "https://store.com/p2",
          "image_url": "https://store.com/i2.png",
          "retailer": "Store B",
          "match_score": 0.2, # BELOW THRESHOLD
          "match_reasons": ["Wrong style"]
        }
      ],
      "total_results": 2
    }

    result = validate_response(json.dumps(raw_data))

    assert len(result.results) == 1
    assert result.results[0].id == "good_match"
    assert result.total_results == 1

def test_validate_response_filters_unreachable_urls(mocker):
    # Mock check_url: True for the first call, False for the second
    mocker.patch("backend_api.json_validator.check_url", side_effect=[True, False])

    raw_data = {
      "query_summary": {"garment_type": "Pants", "detected_style_tags": [], "detected_colours": []},
      "results": [
        {
          "id": "reachable",
          "brand": "X", "product_name": "Y", "garment_type": "Pants", "gender": "Men", "material": "Denim",
          "available_sizes": ["32"], "available_colours": [], "price": {"currency": "USD", "amount": 50},
          "product_url": "https://valid.com", "image_url": "https://valid.com/img.png",
          "retailer": "Shop", "match_score": 0.8, "match_reasons": []
        },
        {
          "id": "broken",
          "brand": "X", "product_name": "Z", "garment_type": "Pants", "gender": "Men", "material": "Denim",
          "available_sizes": ["32"], "available_colours": [], "price": {"currency": "USD", "amount": 50},
          "product_url": "https://broken-link.com", "image_url": "https://broken.com/img.png",
          "retailer": "Shop", "match_score": 0.8, "match_reasons": []
        }
      ],
      "total_results": 2
    }

    result = validate_response(json.dumps(raw_data))

    assert len(result.results) == 1
    assert result.results[0].id == "reachable"

def test_validate_response_invalid_json():
    with pytest.raises(ValueError, match="Invalid JSON from AI"):
        validate_response("This is not JSON.")