import os
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured.")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.8-flash"


def ask_llm(prompt):
    last_error = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text

        except Exception as error:
            last_error = error

            if attempt < 2:
                time.sleep(2)

    raise RuntimeError(
        f"Gemini API request failed after 3 attempts: {last_error}"
    )