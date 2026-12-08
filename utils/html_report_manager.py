import base64
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from config.config_reader import config
from utils.logger import get_logger

logger = get_logger("HTMLReportManager")


class HTMLReportManager:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent

    # ========================================================
    # HTML REPORT CONFIGURATION
    # ========================================================

    @staticmethod
    def is_enabled():

        return config.get_boolean(
            "html",
            "report_enabled",
        )

    @staticmethod
    def get_report_title():

        return config.get(
            "html",
            "report_title",
        )

    @staticmethod
    def is_self_contained():

        return config.get_boolean(
            "html",
            "self_contained",
        )

    # ========================================================
    # REPORT DIRECTORY MANAGEMENT
    # ========================================================

    @classmethod
    def get_report_directory(cls):

        directory = (
            cls.PROJECT_ROOT
            / config.get(
                "html",
                "report_directory",
            )
        ).resolve()

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        return directory

    # ========================================================
    # UNIQUE REPORT PATH GENERATION
    # ========================================================

    @classmethod
    def generate_report_path(cls):

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

        unique_id = uuid4().hex[:8]

        prefix = config.get(
            "html",
            "report_prefix",
        )

        filename = f"{prefix}_{timestamp}_{unique_id}.html"

        report_path = cls.get_report_directory() / filename

        logger.info(
            "HTML report path generated: %s",
            report_path,
        )

        return report_path

    # ========================================================
    # EFFECTIVE REPORT CONFIGURATION
    # ========================================================

    @classmethod
    def get_report_configuration(cls):

        return {
            "enabled": cls.is_enabled(),
            "title": cls.get_report_title(),
            "self_contained": cls.is_self_contained(),
            "directory": str(cls.get_report_directory()),
        }

    # ========================================================
    # PYTEST HTML PLUGIN CONFIGURATION
    # ========================================================

    @classmethod
    def configure_pytest(cls, pytest_config):

        if hasattr(pytest_config, "workerinput"):
            pytest_config.option.htmlpath = None

            logger.info("HTML report generation delegated to Pytest controller")

            return

        if not cls.is_enabled():
            pytest_config.option.htmlpath = None

            logger.info("HTML reporting disabled")

            return

        if not pytest_config.pluginmanager.hasplugin("html"):
            raise RuntimeError(
                "pytest-html plugin is unavailable. Install it using: pip install pytest-html"
            )

        report_path = cls.generate_report_path()

        pytest_config.option.htmlpath = str(report_path)

        pytest_config.option.self_contained_html = cls.is_self_contained()

        logger.info(
            "HTML reporting enabled | Report: %s",
            report_path,
        )

        logger.info(
            "Self-contained HTML report: %s",
            cls.is_self_contained(),
        )

    # ========================================================
    # FAILURE EVIDENCE ATTACHMENTS
    # ========================================================

    @classmethod
    def attach_failure_evidence(cls, report):

        if not cls.is_enabled():
            return

        from pytest_html import extras

        report_extras = list(getattr(report, "extras", []) or [])

        artifacts = (
            getattr(
                report,
                "failure_artifacts",
                {},
            )
            or {}
        )

        # ----------------------------------------------------
        # Attach failure screenshot
        # ----------------------------------------------------

        screenshot = artifacts.get("screenshot")

        if screenshot:
            try:
                screenshot_path = Path(screenshot).resolve()

                if screenshot_path.is_file():
                    encoded_image = base64.b64encode(screenshot_path.read_bytes()).decode("ascii")

                    report_extras.append(
                        extras.png(
                            encoded_image,
                            name="Failure Screenshot",
                        )
                    )

                    logger.info(
                        "Screenshot attached to HTML report: %s",
                        screenshot_path,
                    )

                else:
                    logger.warning(
                        "Screenshot file not found: %s",
                        screenshot_path,
                    )

            except Exception:
                logger.exception("Failed to attach screenshot to HTML report")

        # ----------------------------------------------------
        # Attach page source XML
        # ----------------------------------------------------

        page_source = artifacts.get("page_source")

        if page_source:
            try:
                source_path = Path(page_source).resolve()

                if source_path.is_file():
                    report_extras.append(
                        extras.url(
                            source_path.as_uri(),
                            name="Page Source XML",
                        )
                    )

                    logger.info(
                        "Page source attached to HTML report: %s",
                        source_path,
                    )

                else:
                    logger.warning(
                        "Page source file not found: %s",
                        source_path,
                    )

            except Exception:
                logger.exception("Failed to attach page source to HTML report")

        report.extras = report_extras

    # ========================================================
    # EXECUTION RECORDING ATTACHMENT
    # ========================================================

    @classmethod
    def attach_recording(cls, report, recording_path):

        if not cls.is_enabled():
            return

        if not recording_path:
            return

        from pytest_html import extras

        try:
            video_path = Path(recording_path).resolve()

            if not video_path.is_file():
                logger.warning(
                    "Recording file not found: %s",
                    video_path,
                )

                return

            report_extras = list(getattr(report, "extras", []) or [])

            report_extras.append(
                extras.url(
                    video_path.as_uri(),
                    name="Execution Recording",
                )
            )

            report.extras = report_extras

            logger.info(
                "Recording attached to HTML report: %s",
                video_path,
            )

        except Exception:
            logger.exception("Failed to attach recording to HTML report")
