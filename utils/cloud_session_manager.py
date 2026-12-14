from datetime import datetime, timezone
from time import monotonic

from utils.logger import get_logger

logger = get_logger("CloudSessionManager")


class CloudSessionManager:
    def __init__(
        self,
        driver,
        test_name=None,
        worker_id="master",
    ):
        self.driver = driver
        self.session_id = driver.session_id
        self.test_name = test_name or "Cloud Automation"
        self.worker_id = worker_id

        self.started_at = datetime.now(timezone.utc)
        self.start_time = monotonic()

        self.end_time = None
        self.status = "running"
        self.closed = False
        self.remote_status_updated = False

        logger.info(
            "Cloud session registered | Session: %s | Worker: %s",
            self.session_id,
            self.worker_id,
        )

    def get_session_id(self):
        return self.session_id

    def get_duration(self):
        return round(
            (self.end_time if self.end_time is not None else monotonic()) - self.start_time, 2
        )

    def get_session_details(self):
        return {
            "provider": "lambdatest",
            "session_id": self.session_id,
            "test_name": self.test_name,
            "worker_id": self.worker_id,
            "started_at": self.started_at.isoformat(),
            "duration_seconds": self.get_duration(),
            "status": self.status,
            "remote_status_updated": self.remote_status_updated,
            "closed": self.closed,
        }

    def update_status(self, status):
        if status not in {"passed", "failed"}:
            raise ValueError("Cloud status must be passed or failed.")

        if self.closed:
            raise RuntimeError("Cloud session is already closed.")

        self.status = status

        try:
            self.driver.execute_script(f"lambda-status={status}")

            self.remote_status_updated = True

            logger.info(
                "Cloud session status updated | Session: %s | Status: %s",
                self.session_id,
                status,
            )

            return True

        except Exception as exc:
            self.remote_status_updated = False

            logger.warning(
                "Cloud status update failed | Session: %s | Error: %s",
                self.session_id,
                type(exc).__name__,
            )

            return False

    def close_session(self):
        if self.closed:
            return True

        try:
            self.driver.quit()
            self.closed = True
            self.end_time = monotonic()
            if self.status == "running":
                self.status = "not_reported"

            logger.info(
                "Cloud session closed | Session: %s | Duration: %s seconds",
                self.session_id,
                self.get_duration(),
            )

            return True

        except Exception as exc:
            logger.error(
                "Cloud session cleanup failed | Session: %s | Error: %s",
                self.session_id,
                type(exc).__name__,
            )

            return False
