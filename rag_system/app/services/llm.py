import httpx

from app.core.config import settings


def generate_response(
    prompt: str,
    system_prompt: str,
    json_mode: bool = False,
    response_schema: dict | None = None
) -> str:

    payload = {
        "model": settings.LLM_MODEL,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 512
        }
    }

    if response_schema is not None:
        payload["format"] = response_schema

    elif json_mode:
        payload["format"] = "json"

    response = httpx.post(
        f"{settings.OLLAMA_BASE_URL}/api/generate",
        json=payload,
        timeout=120.0
    )

    response.raise_for_status()

    return response.json()["response"].strip()