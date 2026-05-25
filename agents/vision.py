"""Vision API: extract text/content from medical images."""

import base64
import mimetypes

import openai

from config import OPENAI_API_KEY

_client = None


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        _client = openai.OpenAI(api_key=OPENAI_API_KEY)
    return _client


async def extract_image_content_with_openai(image_bytes: bytes, filename: str) -> str:
    """Use OpenAI Vision API to extract medical content from an image."""
    mime_type, _ = mimetypes.guess_type(filename)
    if not mime_type:
        mime_type = "image/png"
    url = f"data:{mime_type};base64,{base64.b64encode(image_bytes).decode()}"
    client = _get_client()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Extract all the medical content from this lab report or scan image. Return as plain text.",
                    },
                    {"type": "image_url", "image_url": {"url": url}},
                ],
            }
        ],
        max_tokens=1024,
    )
    return response.choices[0].message.content.strip()
