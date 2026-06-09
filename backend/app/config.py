import os
from dataclasses import dataclass
from pathlib import Path


def load_dotenv() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = value


load_dotenv()


@dataclass(frozen=True)
class AISettings:
    provider: str = "openai"
    fallback_mode: str = "message"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    openai_base_url: str = "https://api.openai.com/v1/responses"
    openai_timeout_seconds: int = 30
    openai_max_output_tokens: int = 1200
    openai_temperature: float = 0.2


def get_ai_settings() -> AISettings:
    return AISettings(
        provider=os.getenv("AI_PROVIDER", "openai").strip().lower() or "openai",
        fallback_mode=os.getenv("AI_FALLBACK_MODE", "message").strip().lower() or "message",
        openai_api_key=(os.getenv("OPENAI_API_KEY") or "").strip() or None,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip() or "gpt-4.1-mini",
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1/responses").strip() or "https://api.openai.com/v1/responses",
        openai_timeout_seconds=_safe_int(os.getenv("OPENAI_TIMEOUT_SECONDS"), default=30),
        openai_max_output_tokens=_safe_int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS"), default=1200),
        openai_temperature=_safe_float(os.getenv("OPENAI_TEMPERATURE"), default=0.2),
    )


def _safe_int(value: str | None, *, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


def _safe_float(value: str | None, *, default: float) -> float:
    try:
        return float(value) if value is not None else default
    except ValueError:
        return default
