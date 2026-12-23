import httpx

from app.core.config import settings


async def generate_response(
    system_prompt: str,
    user_prompt: str,
) -> str:

    url = f"{settings.OLLAMA_BASE_URL}/api/chat"

    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_ctx": 8192,
        },
    }

    try:
        async with httpx.AsyncClient(
            timeout=settings.OLLAMA_TIMEOUT
        ) as client:

            response = await client.post(
                url,
                json=payload,
            )

            response.raise_for_status()

            result = response.json()

            return result["message"]["content"]

    except httpx.ConnectError:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running."
        )

    except httpx.TimeoutException:
        raise RuntimeError(
            "AI response timed out. Try a shorter question."
        )

    except httpx.HTTPStatusError as error:
        raise RuntimeError(
            f"Ollama error: {error.response.text}"
        )