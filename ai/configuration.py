import configparser
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AIConfig:
    enabled: bool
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
        if section["provider"] != "openai":
            raise ValueError("Unsupported AI provider")
        model = os.getenv("OPENAI_MODEL", section["model"]).strip()
        timeout = section.getint("timeout_seconds")
        input_limit = section.getint("max_input_chars")
        output_limit = section.getint("max_output_tokens")
        if not model or not 1 <= timeout <= 120:
            raise ValueError("Invalid AI model or timeout")
        if not 1 <= input_limit <= 50000 or not 16 <= output_limit <= 4096:
            raise ValueError("Invalid AI input or output limit")
        return cls(enabled == "true", model, timeout, input_limit, output_limit)
