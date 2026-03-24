import base64
from backend_api.api_config import API_KEY, MODEL_NAME
import google.genai as genai
from google.genai import types

def query_ai(prompt: str, image_base64: str) -> str:
    client = genai.Client(api_key=API_KEY)
    image_bytes = base64.b64decode(image_base64)

    # Enable Google Search grounding so Gemini finds real product URLs
    grounding_tool = types.Tool(
        google_search=types.GoogleSearch()
    )

    config = types.GenerateContentConfig(
        tools=[grounding_tool]
    )

    return client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_text(text=prompt),
            types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
        ],
        config=config,
    ).text
