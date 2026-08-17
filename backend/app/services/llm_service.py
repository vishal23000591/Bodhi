import json
import re

import requests
from tenacity import retry, stop_after_attempt, wait_fixed

from app.config import settings

_HEADERS = {
    "Authorization": f"Bearer {settings.openrouter_api_key}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://bodhi.local",
    "X-Title": "Bodhi",
}


class LLMError(Exception):
    pass


@retry(stop=stop_after_attempt(3), wait=wait_fixed(2), reraise=True)
def _call(messages: list[dict], temperature: float = 0.4, max_tokens: int = 1200) -> str:
    payload = {
        "model": settings.openrouter_model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        # Nemotron is a reasoning model that otherwise prepends chain-of-thought text to `content`,
        # which both wastes max_tokens and breaks JSON parsing. This routes reasoning to a separate
        # field instead of `content`.
        "reasoning": {"exclude": True},
    }
    resp = requests.post(
        f"{settings.openrouter_base_url}/chat/completions",
        headers=_HEADERS,
        json=payload,
        timeout=60,
    )
    if resp.status_code != 200:
        raise LLMError(f"OpenRouter error {resp.status_code}: {resp.text[:500]}")
    data = resp.json()
    choices = data.get("choices") or []
    if not choices:
        raise LLMError(f"OpenRouter returned no choices: {data}")
    return choices[0]["message"]["content"]


def generate_text(system_prompt: str, user_prompt: str, temperature: float = 0.4, max_tokens: int = 1200) -> str:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return _call(messages, temperature=temperature, max_tokens=max_tokens)


def _extract_json(raw: str) -> dict:
    raw = raw.strip()
    raw = re.sub(r"^```(json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise LLMError(f"Could not parse JSON from LLM output: {raw[:300]}")


def generate_json(system_prompt: str, user_prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> dict:
    strict_system = (
        system_prompt
        + "\n\nYou MUST respond with valid JSON only. No markdown fences, no commentary, no explanation text."
    )
    raw = generate_text(strict_system, user_prompt, temperature=temperature, max_tokens=max_tokens)
    return _extract_json(raw)
