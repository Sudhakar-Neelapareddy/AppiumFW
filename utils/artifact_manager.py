import os
import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from config.config_reader import config
from utils.logger import get_logger, get_worker_id
from utils.run_context import evidence_path

logger = get_logger("ArtifactManager")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def screenshot_directory(status="failures"):
    return (
        evidence_path(config, PROJECT_ROOT / "screenshots" / config.get("framework", "application"))
        / status
    )


def page_source_directory():
    return evidence_path(
        config, PROJECT_ROOT / "reports" / config.get("framework", "application") / "page_sources"
    )


class ArtifactManager:
    @staticmethod
    def create_directories():

        screenshot_directory().mkdir(
            parents=True,
            exist_ok=True,
        )

        page_source_directory().mkdir(
            parents=True,
            exist_ok=True,
        )

    @staticmethod
    def generate_filename(test_name, phase="call"):

        safe_name = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            test_name,
        )[:100]

        safe_phase = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            phase,
        )[:20]

        worker_id = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            get_worker_id(),
        )[:20]

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

        process_id = os.getpid()

        unique_id = uuid4().hex[:8]

        return f"{worker_id}_{safe_name}_{safe_phase}_{timestamp}_{process_id}_{unique_id}"

    @staticmethod
    def capture_screenshot(driver, filename, directory=None):

        directory = screenshot_directory() if directory is None else directory
        screenshot_path = directory / f"{filename}.png"

        try:
            directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            captured = driver.save_screenshot(str(screenshot_path))

            if not captured:
                logger.error("Screenshot capture returned False")

                return None

            logger.info(
                "Screenshot saved: %s",
                screenshot_path,
            )

            return screenshot_path

        except Exception:
            logger.exception("Failed to capture screenshot")

            return None

    @classmethod
    def capture_final_screenshot(cls, driver, test_name):
        try:
            filename = cls.generate_filename(test_name, phase="final")
            return cls.capture_screenshot(driver, filename, screenshot_directory("success"))
        except Exception:
            logger.exception("Failed to capture final screenshot")
            return None

    @staticmethod
    def capture_page_source(driver, filename):

        source_path = page_source_directory() / f"{filename}.xml"

        try:
            page_source_directory().mkdir(
                parents=True,
                exist_ok=True,
            )

            page_source = driver.page_source

            source_path.write_text(
                page_source,
                encoding="utf-8",
            )

            logger.info(
                "Page source saved: %s",
                source_path,
            )

            return source_path

        except Exception:
            logger.exception("Failed to capture page source")

            return None

    @classmethod
    def capture_failure(
        cls,
        driver,
        test_name,
        phase="call",
    ):

        artifacts = {
            "screenshot": None,
            "page_source": None,
        }

        if driver is None:
            logger.warning("Failure artifacts skipped: Driver unavailable")

            return artifacts

        try:
            filename = cls.generate_filename(
                test_name,
                phase,
            )

            logger.info(
                "Capturing failure artifacts: %s | Phase: %s",
                test_name,
                phase,
            )

            artifacts["screenshot"] = cls.capture_screenshot(
                driver,
                filename,
            )

            artifacts["page_source"] = cls.capture_page_source(
                driver,
                filename,
            )

            logger.info(
                "Artifact capture completed | Screenshot: %s | XML: %s",
                artifacts["screenshot"] is not None,
                artifacts["page_source"] is not None,
            )

        except Exception:
            logger.exception("Unexpected failure during artifact collection")

        return artifacts
