# app/utils/gemini.py
from __future__ import annotations

import time
from typing import List, Optional

import google.generativeai as genai
from app.config import settings

if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)


def _extract_vector(resp) -> List[float]:
    """
    Extract a single embedding vector from various possible response shapes
    across google-generativeai versions.

    Supported shapes:
    - {"embedding": [floats]}
    - {"embedding": {"values": [floats]}}
    - object.embedding.values (SDK object types)
    - object.embedding (list[float])
    - object.values (list[float])
    """
    if resp is None:
        raise ValueError("Empty embedding response")

    if isinstance(resp, dict) and "embedding" in resp:
        emb = resp["embedding"]
        if isinstance(emb, dict) and "values" in emb:
            return list(emb["values"])
        if isinstance(emb, list):
            return list(emb)

    if hasattr(resp, "embedding"):
        emb = getattr(resp, "embedding")
        if hasattr(emb, "values"):
            return list(emb.values)
        if isinstance(emb, list):
            return list(emb)

    if hasattr(resp, "values"):
        return list(resp.values)

    # Older/batch-like dicts sometimes return {"data": [{"embedding": ...}]}
    if isinstance(resp, dict) and "data" in resp:
        data = resp["data"]
        if isinstance(data, list) and data:
            first = data[0]
            if isinstance(first, dict) and "embedding" in first:
                emb = first["embedding"]
                if isinstance(emb, dict) and "values" in emb:
                    return list(emb["values"])
                if isinstance(emb, list):
                    return list(emb)

    raise RuntimeError(f"Unexpected embedding response shape: {type(resp)} – {resp}")


def embed_texts(texts: List[str], *, max_retries: int = 3, backoff_base: float = 0.6) -> List[List[float]]:
    """
    Robust per-item embedder. Always returns a flat List[List[float]], shape (n, d).
    Retries transient errors with exponential backoff.
    """
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set")

    model = settings.EMBEDDING_MODEL or "models/text-embedding-004"
    out: List[List[float]] = []

    for i, t in enumerate(texts):
        if not isinstance(t, str):
            t = str(t)

        last_err: Optional[Exception] = None
        for attempt in range(1, max_retries + 1):
            try:
                # Call per item for more reliable/consistent response shapes
                resp = genai.embed_content(model=model, content=t)
                vec = _extract_vector(resp)

                # Sanity: non-empty numeric vector
                if not isinstance(vec, list) or not vec:
                    raise RuntimeError(f"Empty/invalid embedding for item {i}")
                out.append(vec)
                break
            except Exception as e:
                last_err = e
                # Exponential backoff: 0.6s, 1.2s, 2.4s...
                time.sleep(backoff_base * (2 ** (attempt - 1)))
        else:
            # Exhausted retries
            raise RuntimeError(f"Embedding failed for item {i}: {last_err}") from last_err

    return out


def generate_with_gemini(system_prompt: str, user_prompt: str, model: str | None = None) -> str:
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set")

    m = model or settings.GEMINI_MODEL or "gemini-1.5-flash"
    # Normalize: generation models should NOT be prefixed with "models/"
    if m.startswith("models/"):
        m = m.split("/", 1)[1]

    prompt = f"{system_prompt}\n\n{user_prompt}" if system_prompt else user_prompt
    resp = genai.GenerativeModel(m).generate_content(prompt)

    text = getattr(resp, "text", None)
    if isinstance(text, str) and text:
        return text
    try:
        return resp.candidates[0].content.parts[0].text
    except Exception:
        return ""
