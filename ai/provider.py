import json
import os
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ai.configuration import AIConfig


class AIError(RuntimeError):
    pass


class Provider(Protocol):
    def complete(self, instructions: str, text: str) -> str: ...


class OpenAIProvider:
    def __init__(self, config: AIConfig):
        self.config = config

    def complete(self, instructions: str, text: str) -> str:
        if not self.config.enabled:
            raise AIError("AI is disabled")
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if not key:
            raise AIError("OPENAI_API_KEY is missing")
        if len(instructions) + len(text) > self.config.max_input_chars:
            raise AIError("AI input limit exceeded")
        payload = {
            "model": self.config.model,
            "instructions": instructions,
            "input": text,
            "max_output_tokens": self.config.max_output_tokens,
            "store": False,
        }
        request = Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.config.timeout) as response:
                result = json.load(response)
        except HTTPError as error:
            raise AIError(f"AI HTTP error {error.code}") from None
        except (URLError, TimeoutError, ValueError, OSError):
            raise AIError("AI request failed") from None
        if result.get("status") != "completed":
            raise AIError("AI response incomplete")
        output = "\n".join(
            part["text"]
            for item in result.get("output", [])
            if item.get("type") == "message"
            for part in item.get("content", [])
            if part.get("type") == "output_text"
        ).strip()
        if not output:
            raise AIError("AI returned no text")
        return output


class ClaudeProvider:
    def __init__(self, config: AIConfig):
        self.config = config
        self.usage = {}

    def complete(self, instructions: str, text: str) -> str:
        if not self.config.enabled:
            raise AIError("AI is disabled")
        if len(instructions) + len(text) > self.config.max_input_chars:
            raise AIError("AI input limit exceeded")
        if not os.getenv("ANTHROPIC_API_KEY", "").strip():
            raise AIError("ANTHROPIC_API_KEY is missing")
        try:
            from anthropic import Anthropic, APIError
        except ImportError:
            raise AIError("Install the optional anthropic SDK") from None
        try:
            with Anthropic(timeout=self.config.timeout, max_retries=0) as client:
                model = self.config.model
                if model == "auto":
                    model = next(
                        (m.id for m in client.models.list() if "sonnet" in m.id.lower()), None
                    )
                    if not model:
                        raise AIError("No Sonnet model available; set ANTHROPIC_MODEL")
                response = client.messages.create(
                    model=model,
                    system=instructions,
                    max_tokens=self.config.max_output_tokens,
                    messages=[{"role": "user", "content": text}],
                )
        except APIError as error:
            raise AIError(f"Claude request failed: {type(error).__name__}") from None
        self.usage = {
            "model": model,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        if response.stop_reason != "end_turn":
            raise AIError(f"Claude response incomplete: {response.stop_reason}")
        output = "\n".join(b.text for b in response.content if b.type == "text").strip()
        if not output:
            raise AIError("Claude returned no text")
        return output


def create_provider(config: AIConfig):
    return ClaudeProvider(config) if config.provider == "claude" else OpenAIProvider(config)
