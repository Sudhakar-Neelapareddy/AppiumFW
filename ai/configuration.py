import configparser
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AIConfig:
    enabled: bool
    provider: str
    model: str
    timeout: int
    max_input_chars: int
    max_output_tokens: int

    @classmethod
    def load(cls):
        parser = configparser.ConfigParser(interpolation=None)
        path = Path(__file__).resolve().parents[1] / "config" / "ai.ini"

        with path.open(encoding="utf-8") as file:
            parser.read_file(file)

        section = parser["ai"]

        enabled = os.getenv("AI_ENABLED", section["enabled"]).strip().lower()

        if enabled not in {"true", "false"}:
            raise ValueError("AI_ENABLED must be true or false")

        provider = os.getenv("AI_PROVIDER", section["provider"]).strip().lower()

        if provider not in {"openai", "claude"}:
            raise ValueError("Unsupported AI provider")

        model = os.getenv(
            "ANTHROPIC_MODEL" if provider == "claude" else "OPENAI_MODEL",
            section["model"],
        ).strip()

        timeout = section.getint("timeout_seconds")
        input_limit = section.getint("max_input_chars")
        output_limit = section.getint("max_output_tokens")

        if not model or not 1 <= timeout <= 300:
            raise ValueError("Invalid AI model or timeout")

        if not 1 <= input_limit <= 50000 or not 16 <= output_limit <= 16384:
            raise ValueError("Invalid AI input or output limit")

        return cls(
            enabled == "true",
            provider,
            model,
            timeout,
            input_limit,
            output_limit,
        )
