import base64
from pathlib import Path

from config.config_reader import config
from utils.artifact_manager import ArtifactManager
from utils.logger import get_logger
from utils.run_context import evidence_path

logger = get_logger("RecordingManager")

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class RecordingManager:
    def __init__(self, driver, test_name):

        self.directory = evidence_path(
            config, PROJECT_ROOT / "recordings" / config.get("framework", "application")
        )
        self.driver = driver
        self.test_name = test_name
        self.is_recording = False

        self.enabled = config.get_boolean(
            "recording",
            "enabled",
        )

        self.retain = (
            config.get(
                "recording",
                "retain",
            )
            .strip()
            .lower()
        )

        self.time_limit = config.get_int(
            "recording",
            "time_limit",
        )

        self.bit_rate = config.get_int(
            "recording",
            "bit_rate",
        )

        if self.retain not in ("failed", "all", "none"):
            raise ValueError("Recording retain must be failed, all or none")

        if not 1 <= self.time_limit <= 180:
            raise ValueError("Recording time limit must be between 1 and 180 seconds")

        if self.bit_rate <= 0:
            raise ValueError("Recording bit rate must be greater than zero")

    def start_recording(self):

        if not self.enabled or self.retain == "none":
            logger.debug("Screen recording disabled")

            return False

        if self.is_recording:
            logger.warning("Screen recording already started")

            return False

        try:
            self.driver.start_recording_screen(
                timeLimit=self.time_limit,
                bitRate=self.bit_rate,
            )

            self.is_recording = True

            logger.info(
                "Screen recording started: %s",
                self.test_name,
            )

            return True

        except Exception:
            logger.exception("Failed to start screen recording")

            return False

    def should_retain(self, failed):

        if self.retain == "all":
            return True

        if self.retain == "failed":
            return failed

        return False

    def stop_recording(self, failed=False):

        if not self.is_recording:
            return None

        try:
            recording = self.driver.stop_recording_screen()

            logger.info(
                "Screen recording stopped: %s",
                self.test_name,
            )

            if not recording:
                logger.warning("No recording data received")

                return None

            if not self.should_retain(failed):
                logger.info("Recording discarded based on retention policy")

                return None

            return self.save_recording(
                recording,
                failed,
            )

        except Exception:
            logger.exception("Failed to stop screen recording")

            return None

        finally:
            self.is_recording = False

    def save_recording(self, recording, failed=False):

        try:
            if failed:
                directory = self.directory / "failures"
                status = "failed"

            else:
                directory = self.directory / "success"
                status = "passed"

            directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            filename = ArtifactManager.generate_filename(
                self.test_name,
                status,
            )

            recording_path = directory / f"{filename}.mp4"

            video_data = base64.b64decode(
                recording,
                validate=True,
            )

            if not video_data:
                logger.warning("Decoded recording is empty")

                return None

            recording_path.write_bytes(video_data)

            logger.info(
                "Screen recording saved: %s",
                recording_path,
            )

            return recording_path

        except Exception:
            logger.exception("Failed to save screen recording")

            return None
