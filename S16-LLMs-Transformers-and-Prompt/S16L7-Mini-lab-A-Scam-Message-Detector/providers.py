"""One small interface over five ways to call an LLM, so prompts, settings and costs can be compared fairly.

  openai     OpenAI Responses API (openai SDK)            OPENAI_API_KEY
  anthropic  Anthropic Messages API (anthropic SDK)       ANTHROPIC_API_KEY
  gemini     Gemini API (google-genai SDK)                GEMINI_API_KEY
  groq       GroqCloud, OpenAI-compatible endpoint       GROQ_API_KEY
  ollama     Ollama on your machine, OpenAI-compatible   no key (http://localhost:11434)
  local      Hugging Face Transformers in this process  no key, no server (small model, CPU)

Keys are read from the environment only (see .env.example); they are never printed or logged.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

DEFAULT_MODELS = {             # checked 2026-11-30 on each provider's models page; change them in one place
    "openai": "gpt-6.2-sol",
    "anthropic": "claude-haiku-5-5",
    "gemini": "gemini-3.5-flash-lite",
    "groq": "openai/gpt-oss-20b",
    "ollama": "qwen3.5:2b",
    "local": "HuggingFaceTB/SmolLM2-135M-Instruct",
}


@dataclass
class Result:
    provider: str
    model: str
    text: str
    input_tokens: int
    output_tokens: int
    seconds: float
    raw: dict = field(default_factory=dict, repr=False)


def _need(var: str) -> str:
    value = os.getenv(var)
    if not value:
        raise RuntimeError(f"{var} is not set (copy .env.example to .env and fill it, or export it in your shell)")
    return value


SAMPLING_NOTE = ("{p} models current in late 2026 reject temperature / top_p (HTTP 400); control them with an effort "
                 "level instead. Sampling settings still apply to Gemini, Groq, Ollama and local open models.")


def complete(provider: str, prompt: str, system: str = "", model: str | None = None, temperature: float | None = None,
             top_p: float | None = None, effort: str | None = "low", max_tokens: int = 300, http_client=None) -> Result:
    """Send one prompt with the same system text and output limit to any provider.

    temperature / top_p: Gemini, Groq, Ollama, local. effort ("low" | "medium" | "high"): OpenAI (reasoning.effort)
    and Anthropic (output_config.effort), whose current models no longer accept sampling parameters.
    """
    model = model or DEFAULT_MODELS[provider]
    t0 = time.perf_counter()
    if provider in ("openai", "anthropic") and (temperature is not None or top_p is not None):
        raise ValueError(SAMPLING_NOTE.format(p=provider.capitalize()))
    if provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=_need("OPENAI_API_KEY"), http_client=http_client)
        kw = {"reasoning": {"effort": effort}} if effort else {}
        r = client.responses.create(model=model, instructions=system or None, input=prompt, max_output_tokens=max_tokens, **kw)
        return Result(provider, model, r.output_text, r.usage.input_tokens, r.usage.output_tokens, time.perf_counter() - t0)
    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic(api_key=_need("ANTHROPIC_API_KEY"), http_client=http_client)
        kw = {"system": system} if system else {}
        if effort:
            kw["output_config"] = {"effort": effort}
        r = client.messages.create(model=model, max_tokens=max_tokens, messages=[{"role": "user", "content": prompt}], **kw)
        text = "".join(b.text for b in r.content if b.type == "text")       # skips thinking blocks
        return Result(provider, model, text, r.usage.input_tokens, r.usage.output_tokens, time.perf_counter() - t0)
    if provider == "gemini":
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=_need("GEMINI_API_KEY"),
                              http_options=types.HttpOptions(httpx_client=http_client) if http_client else None)
        cfg = types.GenerateContentConfig(system_instruction=system or None, temperature=temperature, top_p=top_p, max_output_tokens=max_tokens)
        r = client.models.generate_content(model=model, contents=prompt, config=cfg)
        u = r.usage_metadata
        return Result(provider, model, r.text or "", u.prompt_token_count or 0, u.candidates_token_count or 0, time.perf_counter() - t0)
    if provider in ("groq", "ollama"):
        from openai import OpenAI
        base = "https://api.groq.com/openai/v1" if provider == "groq" else os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        key = _need("GROQ_API_KEY") if provider == "groq" else "ollama"      # Ollama ignores the key but the SDK needs one
        client = OpenAI(api_key=key, base_url=base, http_client=http_client)
        msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        kw = {k: v for k, v in (("temperature", temperature), ("top_p", top_p)) if v is not None}
        r = client.chat.completions.create(model=model, messages=msgs, max_tokens=max_tokens, **kw)
        return Result(provider, model, r.choices[0].message.content or "", r.usage.prompt_tokens, r.usage.completion_tokens, time.perf_counter() - t0)
    if provider == "local":
        from local_model import generate
        text, n_in, n_out = generate(prompt, system, temperature=temperature or 0.0, top_p=top_p, max_new_tokens=max_tokens)
        return Result(provider, model, text, n_in, n_out, time.perf_counter() - t0)
    raise ValueError(f"unknown provider {provider!r}; choose from {', '.join(DEFAULT_MODELS)}")


def available() -> list[str]:
    """Providers you can call right now (a key is set, or no key is needed)."""
    keys = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY", "groq": "GROQ_API_KEY"}
    return [p for p in DEFAULT_MODELS if p not in keys or os.getenv(keys[p])]
