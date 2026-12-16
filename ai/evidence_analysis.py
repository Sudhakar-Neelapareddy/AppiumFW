"""Bounded local evidence inspection; only fixed metadata is sent to AI."""

import json
import re
from pathlib import Path

from ai.evidence import inspect_hierarchy
from ai.provider import AIError

SIGNALS = {
    "automation": (
        "NoSuchElementException",
        "StaleElementReferenceException",
        "InvalidSelectorException",
    ),
    "environment": (
        "InvalidSessionIdException",
        "ConnectionRefusedError",
        "SessionNotCreatedException",
    ),
    "data": ("JSONDecodeError", "ValidationError"),
    "unknown": ("AssertionError", "TimeoutException"),
}


def inspect_log(path):
    with path.open("rb") as stream:
        raw = stream.read(2_000_001)
    truncated = len(raw) > 2_000_000
    text = raw[:2_000_000].decode("utf-8", errors="replace")
    counts = {
        name: len(re.findall(r"\b" + name + r"\b", text))
        for names in SIGNALS.values()
        for name in names
    }
    return {"signals": {k: v for k, v in counts.items() if v}, "truncated": truncated}


def inspect_image(path):
    from PIL import Image, ImageStat

    if path.stat().st_size > 20_000_000:
        raise AIError("Image too large")
    with Image.open(path) as img:
        if img.width * img.height > 10_000_000 or img.format not in {"PNG", "JPEG", "WEBP"}:
            raise AIError("Unsupported image size or format")
        img.verify()
    with Image.open(path) as img:
        extrema = ImageStat.Stat(img.convert("RGB")).extrema
        return {
            "width": img.width,
            "height": img.height,
            "uniform_color": all(lo == hi for lo, hi in extrema),
        }


def analyze(screenshot=None, log=None, xml=None, provider=None):
    if not any((screenshot, log, xml)):
        raise AIError("At least one evidence file required")
    metadata = {}
    if screenshot:
        metadata["screenshot"] = inspect_image(screenshot)
    if log:
        metadata["log"] = inspect_log(log)
    if xml:
        metadata["hierarchy"] = inspect_hierarchy(xml, Path(xml).resolve().parent)
    signals = metadata.get("log", {}).get("signals", {})
    categories = [
        category
        for category, names in SIGNALS.items()
        if category != "unknown" and any(name in signals for name in names)
    ]
    result = {
        "metadata": metadata,
        "category": categories[0] if len(categories) == 1 else "unknown",
        "limitation": "Heuristic evidence only; no confirmed root cause or visual defect.",
    }
    if provider is not None:
        raw = provider.complete(
            "Classify evidence metadata only. Return JSON object with category (application, automation, environment, data, unknown) and investigation (short string). Do not claim confirmed defects.",
            json.dumps(metadata),
        )
        suggestion = json.loads(raw)
        if (
            not isinstance(suggestion, dict)
            or suggestion.get("category")
            not in {"application", "automation", "environment", "data", "unknown"}
            or not isinstance(suggestion.get("investigation"), str)
            or not 0 < len(suggestion["investigation"].strip()) <= 2000
        ):
            raise AIError("Invalid evidence analysis response")
        result["ai_suggestion"] = {k: suggestion[k] for k in ("category", "investigation")}
    return result
