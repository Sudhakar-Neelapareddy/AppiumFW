"""Opt-in, local-only recommendations for terminal locator wait failures."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.advanced import save_draft
from ai.healing import plan


def recommend(driver, locator, output=None):
    if os.getenv("AI_HEALING_ENABLED", "false").lower() != "true":
        return None
    if not isinstance(locator, (tuple, list)) or len(locator) != 2:
        return None
    strategy, target = locator
    if (
        strategy not in {"id", "accessibility id"}
        or not isinstance(target, str)
        or not target.strip()
    ):
        return None
    if output is None:
        from ai.application_context import artifact_directory
        from config.config_reader import config

        output = artifact_directory(
            config.get("framework", "application"),
            "ai_healing",
            config.config.get("framework", "run_id", fallback=None),
        )
    raw = driver.page_source.encode("utf-8")
    if len(raw) > 2_000_000:
        return None
    with TemporaryDirectory() as directory:
        snapshot = Path(directory) / "ui.xml"
        snapshot.write_bytes(raw)
        result = plan(snapshot, target)
    result["candidates"] = [
        c for c in result["candidates"] if (c["strategy"], c["value"]) != (strategy, target)
    ]
    result["failed_strategy"] = strategy
    result["original_failure_preserved"] = True
    return save_draft(output, "runtime_healing", result)


def wait_with_recommendation(wait, condition, driver, locator, logger):
    from selenium.common.exceptions import TimeoutException

    try:
        return wait.until(condition)
    except TimeoutException:
        try:
            path = recommend(driver, locator)
            if path is not None:
                logger.info("Local healing recommendation saved: %s", path)
        except Exception:
            logger.warning("Healing recommendation unavailable; original failure preserved")
        raise
