"""Send an image plus a prompt to a vision-capable model, the same way for three providers.
prepare_image() keeps images inside the providers' limits; the build_* functions return the exact request bodies."""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

from PIL import Image

from schemas import DocClassification

MAX_SIDE = 1568            # Claude resizes larger images anyway; also a sensible cap for OpenAI and Gemini (fewer tokens)
MODELS = {"openai": "gpt-6.1-terra", "anthropic": "claude-sonnet-5-5", "gemini": "gemini-4-hydrogen"}


def prepare_image(path: str | Path, max_side: int = MAX_SIDE) -> tuple[str, str, tuple[int, int]]:
    im = Image.open(path).convert("RGB")
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    data = buf.getvalue()
    if len(base64.b64encode(data)) > 5 * 1024 * 1024:
        raise ValueError("image above 5 MB after base64: crop or compress it")
    return base64.b64encode(data).decode(), "image/png", im.size


def build_openai(b64: str, mime: str, prompt: str) -> dict:
    """OpenAI Responses API: input_image with a data URL; structured output via text.format json_schema."""
    return {"model": MODELS["openai"], "input": [{"role": "user", "content": [
                {"type": "input_text", "text": prompt},
                {"type": "input_image", "image_url": f"data:{mime};base64,{b64}", "detail": "auto"}]}],
            "text": {"format": {"type": "json_schema", "name": "doc_classification", "strict": True,
                                "schema": {**DocClassification.model_json_schema(), "additionalProperties": False}}}}


def build_anthropic(b64: str, mime: str, prompt: str) -> dict:
    """Anthropic Messages API: an image block (base64) before the text, as the docs recommend."""
    return {"model": MODELS["anthropic"], "max_tokens": 1024, "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": mime, "data": b64}},
                {"type": "text", "text": prompt + "\nReturn only JSON for this schema: " + json.dumps(DocClassification.model_json_schema())}]}]}


def build_gemini(b64: str, mime: str, prompt: str) -> dict:
    """Gemini Interactions API (client.interactions.create): text and an inline image in `input`, JSON via response_format."""
    return {"model": MODELS["gemini"], "input": [{"type": "text", "text": prompt}, {"type": "image", "data": b64, "mime_type": mime}],
            "response_format": {"type": "text", "mime_type": "application/json", "schema": DocClassification.model_json_schema()}}


def call(provider: str, body: dict) -> DocClassification:
    """Real API calls (keys needed). Every reply is validated against the same schema."""
    if provider == "openai":
        from openai import OpenAI
        r = OpenAI().responses.create(**body)
        return DocClassification.model_validate_json(r.output_text)
    if provider == "anthropic":
        import anthropic
        r = anthropic.Anthropic().messages.create(**body)
        return DocClassification.model_validate_json(next(b.text for b in r.content if b.type == "text"))
    from google import genai                                   # pip install google-genai; GEMINI_API_KEY
    interaction = genai.Client().interactions.create(**body)
    return DocClassification.model_validate_json(interaction.output_text)
