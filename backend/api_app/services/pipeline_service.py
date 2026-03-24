from backend_api.prompt_builder import build_prompt
from backend_api.ai_client import query_ai
from backend_api.json_validator import validate_response
from backend_api.retry import retry


def run_pipeline(image_base64, garment_type, garment_subtype=None, gender=None, size=None):
    prompt = build_prompt(garment_type, garment_subtype, gender, size)

    def process():
        response = query_ai(prompt, image_base64)
        return validate_response(response)

    return retry(process)