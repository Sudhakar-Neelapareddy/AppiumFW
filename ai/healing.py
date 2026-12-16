"""Review-only locator recovery; no clicks, source edits or test status changes."""

import hashlib
import json

from ai.locators import candidates
from ai.provider import AIError


def plan(path, target, provider=None):
    before = (
        hashlib.sha256(path.read_bytes()).hexdigest() if path.stat().st_size <= 2_000_000 else None
    )
    result = candidates(path, target)
    if before != hashlib.sha256(path.read_bytes()).hexdigest():
        raise AIError("Snapshot changed")
    items = result["candidates"][:20]
    # Only opaque indices and strategy metadata leave the machine.
    order = sorted(range(len(items)), key=lambda i: items[i]["strategy"] != "id")
    if provider is not None and items:
        metadata = [{"index": i, "strategy": item["strategy"]} for i, item in enumerate(items)]
        response = json.loads(
            provider.complete(
                "Rank candidate indices by general locator stability. Return only a JSON array containing each index exactly once. Do not infer target identity.",
                json.dumps(metadata),
            )
        )
        if (
            not isinstance(response, list)
            or any(type(i) is not int for i in response)
            or sorted(response) != list(range(len(items)))
        ):
            raise AIError("Invalid locator ranking")
        order = response
    return {
        "snapshot_sha256": before,
        "target": target,
        "candidates": [items[i] for i in order],
        "ranking": "AI strategy ranking" if provider is not None and items else "local heuristic",
        "limitation": "Snapshot uniqueness is not proof of identity or stability. No automatic healing.",
    }


def validate_live(driver, candidate):
    """Read-only uniqueness and visibility check on an existing session."""
    strategy, value = candidate["strategy"], candidate["value"]
    if (
        strategy not in {"id", "accessibility id"}
        or not isinstance(value, str)
        or not value.strip()
    ):
        raise AIError("Unsupported locator")
    matches = driver.find_elements(strategy, value)
    return {
        "matches": len(matches),
        "unique_visible": len(matches) == 1 and matches[0].is_displayed(),
        "identity_verified": False,
    }
