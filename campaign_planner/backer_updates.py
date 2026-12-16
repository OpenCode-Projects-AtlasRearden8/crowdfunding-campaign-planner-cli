"""Draft backer updates via an OpenAI-compatible endpoint (default Ollama)."""

import json
from urllib.request import Request, urlopen
from urllib.error import URLError


def draft_update(endpoint, model, context):
    """Send a prompt to an OpenAI-compatible endpoint and return the generated text.

    Args:
        endpoint: base URL of the OpenAI-compatible API (e.g. http://localhost:11434/v1).
        model: model name string (e.g. llama3).
        context: str, the prompt/context to send to the model.

    Returns:
        str: the model's response text, or an error message if the request fails.
    """
    url = f"{endpoint.rstrip('/')}/chat/completions"
    payload = json.dumps({
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a helpful assistant drafting a backer update for a Kickstarter "
                    "campaign. Keep it warm, concise, and factual. Do not invent numbers."
                ),
            },
            {"role": "user", "content": context},
        ],
        "temperature": 0.7,
    }).encode("utf-8")

    req = Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("choices", [{}])[0].get("message", {}).get("content", "")
    except URLError as e:
        return f"[Error contacting LLM endpoint: {e}]"
    except Exception as e:
        return f"[Unexpected error: {e}]"
