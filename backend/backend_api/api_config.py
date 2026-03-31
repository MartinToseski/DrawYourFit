from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise EnvironmentError("GEMINI_API_KEY is not set in environment or .env file")

MODEL_NAME = "gemini-2.5-flash"
MAX_RESULTS = 30