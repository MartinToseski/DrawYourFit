import json
import logging
from backend_api.models import SearchResponse
from backend_api.api_config import MAX_RESULTS
from backend_api.url_validator import check_url


logger = logging.getLogger(__name__)

def validate_response(text: str) -> SearchResponse:
    # Strip accidental markdown fences the model may emit despite instructions
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]  # drop opening fence line
        cleaned = cleaned.rsplit("```", 1)[0]  # drop closing fence

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON from AI: {e}")

    try:
        validated = SearchResponse(**data)
    except Exception as e:
        raise ValueError(f"Response failed schema validation: {e}")

    # Filter out results below the 0.5 match_score threshold instead of rejecting the whole response
    before = len(validated.results)
    validated.results = [p for p in validated.results if p.match_score >= 0.5]
    filtered_scores = before - len(validated.results)
    if filtered_scores:
        logger.warning(f"Filtered out {filtered_scores} result(s) with match_score below 0.5")

    # Filter out results with unreachable URLs instead of rejecting the whole response
    reachable = []
    for product in validated.results:
        if check_url(str(product.product_url)):
            reachable.append(product)
        else:
            logger.warning(f"Filtered out {product.id}: unreachable URL {product.product_url}")
    validated.results = reachable

    # Sort by match_score descending so trimming always keeps the best matches
    validated.results.sort(key=lambda p: p.match_score, reverse=True)

    # Cap at MAX_RESULTS after filtering
    if len(validated.results) > MAX_RESULTS:
        logger.warning(f"Trimming results from {len(validated.results)} to {MAX_RESULTS}")
        validated.results = validated.results[:MAX_RESULTS]

    # Recompute total_results from the actual filtered list rather than trusting the AI's declared value
    validated.total_results = len(validated.results)

    return validated