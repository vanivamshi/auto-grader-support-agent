"""Thin wrapper around the Gemini API: one structured-output call, with retries."""

import os
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Iterable, TypeVar

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from config import MAX_WORKERS, ROOT


def _load_dotenv() -> None:
    """Load KEY=VALUE lines from ./.env into the environment (doesn't override existing vars)."""
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()
client = genai.Client()  # reads GOOGLE_API_KEY

T = TypeVar("T", bound=BaseModel)

RETRYABLE = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 6


class LLMError(RuntimeError):
    pass


def parse(
    *,
    model: str,
    effort: str,
    system: str,
    user: str,
    output_format: type[T],
    max_tokens: int = 16000,
) -> T:
    """Call Gemini and return a validated Pydantic object.

    The Pydantic model's JSON schema is passed as `response_json_schema`, so Gemini
    must answer in exactly that shape; we validate it again with Pydantic.
    `effort` ("low"/"medium"/"high") maps to Gemini's thinking level.
    """
    config = types.GenerateContentConfig(
        system_instruction=system,
        response_mime_type="application/json",
        response_json_schema=output_format.model_json_schema(),
        max_output_tokens=max_tokens,
        thinking_config=types.ThinkingConfig(thinking_level=effort),
    )
    last: Exception | None = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            resp = client.models.generate_content(model=model, contents=user, config=config)
            if not resp.text:
                reason = resp.candidates[0].finish_reason if resp.candidates else resp.prompt_feedback
                raise LLMError(f"empty response ({reason})")
            return output_format.model_validate_json(resp.text)
        except errors.APIError as e:
            if e.code not in RETRYABLE:
                raise LLMError(f"API error {e.code}: {e.message}") from e
            if e.code == 429 and "PerDay" in str(e):
                # Daily quota (e.g. free tier) - waiting seconds won't help.
                raise LLMError(
                    f"daily quota exhausted for {model}. Enable billing on your Google AI "
                    "project, wait for the reset, or set AGENT_MODEL/JUDGE_MODEL to another model."
                ) from e
            last = e
        except (ValidationError, LLMError) as e:  # malformed/empty output: retry
            last = e
        time.sleep(min(60, 2 ** attempt + random.random() * 2))
    raise LLMError(f"gave up after {MAX_ATTEMPTS} attempts: {last}")


def run_parallel(fn: Callable, items: Iterable, desc: str = "") -> list:
    """Run fn over items with a thread pool; preserves input order, logs failures."""
    items = list(items)
    results = [None] * len(items)
    with ThreadPoolExecutor(MAX_WORKERS) as pool:
        futures = {pool.submit(fn, it): i for i, it in enumerate(items)}
        for n, fut in enumerate(as_completed(futures), 1):
            i = futures[fut]
            try:
                results[i] = fut.result()
            except LLMError as e:
                print(f"\n  [{desc}] item {i} failed: {e}")
            print(f"\r  {desc}: {n}/{len(items)}", end="", flush=True)
    print()
    return results
