from pathlib import Path

import allure

from config.config_reader import config
from utils.run_context import evidence_path
from utils.cloud_config_manager import CloudConfigManager
from utils.logger import get_logger, get_worker_id

logger = get_logger("AllureReportManager")


class AllureReportManager:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent

    # ========================================================
    # ALLURE CONFIGURATION
    # ========================================================

    @staticmethod
    def is_enabled():

        return config.get_boolean(
            "allure",
            "report_enabled",
        )

    @staticmethod
    def should_clean_results():

        return config.get_boolean(
            "allure",
            "clean_results",
        )

    # ========================================================
    # SAFE DIRECTORY MANAGEMENT
    # ========================================================

    @classmethod
    def _resolve_directory(cls, config_key):

        directory = (cls.PROJECT_ROOT / config.get("allure", config_key)).resolve()

        allowed_directory = (cls.PROJECT_ROOT / "reports").resolve()

        if not directory.is_relative_to(allowed_directory) or directory == allowed_directory:
            raise ValueError("Allure directories must be located inside the reports directory")

        return directory

    @classmethod
    def get_results_directory(cls):

        directory = cls._resolve_directory("results_directory")

        expected_directory = (
            cls.PROJECT_ROOT / "reports" / config.get("framework", "application") / "allure-results"
        )

        if directory != evidence_path(config, expected_directory):
            raise ValueError(
                "Allure results must use the dedicated reports/<application>/allure-results directory"
            )

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        return directory

    @classmethod
    def get_report_directory(cls):

        directory = cls._resolve_directory("report_directory")

        expected_directory = (
            cls.PROJECT_ROOT / "reports" / config.get("framework", "application") / "allure-report"
        )

        if directory != evidence_path(config, expected_directory):
            raise ValueError(
                "Allure dashboard must use the dedicated reports/<application>/allure-report directory"
            )

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        return directory

    # ========================================================
    # ATTACHMENT CONFIGURATION
    # ========================================================

    @staticmethod
    def should_attach_screenshots():

        return config.get_boolean(
            "allure",
            "attach_screenshots",
        )

    @staticmethod
    def should_attach_page_source():

        return config.get_boolean(
            "allure",
            "attach_page_source",
        )

    @staticmethod
    def should_attach_recordings():

        return config.get_boolean(
            "allure",
            "attach_recordings",
        )

    @staticmethod
    def should_attach_environment():

        return config.get_boolean(
            "allure",
            "attach_environment",
        )

    # ========================================================
    # EFFECTIVE REPORT CONFIGURATION
    # ========================================================

    @classmethod
    def get_report_configuration(cls):

        return {
            "enabled": cls.is_enabled(),
            "results_directory": str(cls.get_results_directory()),
            "report_directory": str(cls.get_report_directory()),
            "clean_results": cls.should_clean_results(),
            "attach_screenshots": (cls.should_attach_screenshots()),
            "attach_page_source": (cls.should_attach_page_source()),
            "attach_recordings": (cls.should_attach_recordings()),
            "attach_environment": (cls.should_attach_environment()),
        }

    # ========================================================
    # PYTEST PLUGIN CONFIGURATION
    # ========================================================

    @classmethod
    def configure_pytest(cls, pytest_config):

        is_worker = hasattr(
            pytest_config,
            "workerinput",
        )

        if not cls.is_enabled():
            pytest_config.option.allure_report_dir = None

            pytest_config.option.clean_alluredir = False

            logger.info("Allure reporting disabled")

            return

        if not pytest_config.pluginmanager.hasplugin("allure_pytest"):
            raise RuntimeError(
                "Allure Pytest plugin is unavailable. Install using: pip install allure-pytest"
            )

        results_directory = cls.get_results_directory()

        cls.get_report_directory()

        pytest_config.option.allure_report_dir = str(results_directory)

        clean_results = cls.should_clean_results() and not is_worker

        pytest_config.option.clean_alluredir = clean_results

        logger.info(
            "Allure reporting enabled | Directory: %s",
            results_directory,
        )

        logger.info(
            "Execution process: %s",
            "Worker" if is_worker else "Controller",
        )

        logger.info(
            "Clean previous Allure results: %s",
            clean_results,
        )

    # ========================================================
    # ENVIRONMENT PROPERTY VALUE ESCAPING
    # ========================================================

    @staticmethod
    def _escape_property_value(value):

        return (
            str(value)
            .replace("\\", "\\\\")
            .replace("\n", "\\n")
            .replace("\r", "\\r")
            .replace("\t", "\\t")
            .replace("=", "\\=")
            .replace(":", "\\:")
            .replace(" ", "\\ ")
        )

    # ========================================================
    # ENVIRONMENT PROPERTIES
    # ========================================================

    @classmethod
    def generate_environment_properties(cls, provider="local", suite="custom"):

        if get_worker_id() != "master":
            logger.debug("Environment properties generation delegated to controller")

            return None
        if not cls.is_enabled():
            return

        if not cls.should_attach_environment():
            return

        properties = {
            "Framework": "AppiumFW",
            "Application": "Cashify",
            "Environment": config.get(
                "framework",
                "environment",
            ).upper(),
            "Platform": config.get(
                "android",
                "platform_name",
            ),
            "Android.Version": config.get(
                "android",
                "platform_version",
            ),
            "Device": config.get(
                "android",
                "device_name",
            ),
            "Appium.Server": config.get(
                "appium",
                "server_url",
            ),
            "Automation.Engine": config.get(
                "android",
                "automation_name",
            ),
            "Test.Data.Source": config.get(
                "test_data",
                "source",
            ),
            "Retry.Enabled": config.get(
                "retry",
                "enabled",
            ),
            "Retry.Count": (
                config.get_int("retry", "max_retries")
                if config.get_boolean("retry", "enabled")
                else 0
            ),
        }
        parallel_enabled = config.get_boolean(
            "parallel",
            "enabled",
        )

        properties["Execution.Mode"] = "Parallel" if parallel_enabled else "Sequential"

        properties["Worker.Count"] = (
            config.get_int("parallel", "workers") if parallel_enabled else 1
        )

        if parallel_enabled:
            properties["Device"] = "Multiple assigned Android devices"

            properties["Android.Version"] = "Device-specific"

            properties["Device.Selection"] = config.get(
                "parallel",
                "device_selection",
            )

        properties["Execution.Provider"] = provider
        properties["Test.Suite"] = suite
        if provider == "lambdatest":
            cloud = CloudConfigManager.get_configuration()
            properties.update(
                {
                    "Application": cloud["app_id"],
                    "Device": cloud["device_name"],
                    "Platform": cloud["platform_name"],
                    "Android.Version": cloud["platform_version"],
                    "Appium.Server": "LambdaTest cloud hub",
                    "Automation.Engine": cloud["automation_name"],
                }
            )

        file_path = cls.get_results_directory() / "environment.properties"

        content = "\n".join(
            f"{key}={cls._escape_property_value(value)}" for key, value in properties.items()
        )

        file_path.write_text(
            content + "\n",
            encoding="utf-8",
        )

        logger.info(
            "Allure environment properties generated: %s",
            file_path,
        )

        return file_path

    # ========================================================
    # CENTRALIZED ATTACHMENT METHOD
    # ========================================================

    @classmethod
    def _attach_file(
        cls,
        file_path,
        name,
        attachment_type,
    ):

        if not cls.is_enabled():
            return

        if not file_path:
            return

        try:
            resolved_path = Path(file_path).resolve()

            if not resolved_path.is_file():
                logger.warning(
                    "Allure attachment file not found: %s",
                    resolved_path,
                )

                return

            if resolved_path.stat().st_size == 0:
                logger.warning(
                    "Allure attachment file is empty: %s",
                    resolved_path,
                )

                return

            allure.attach.file(
                str(resolved_path),
                name=name,
                attachment_type=attachment_type,
            )

            logger.info(
                "Allure attachment submitted | %s | %s",
                name,
                resolved_path,
            )

        except Exception:
            logger.exception(
                "Allure attachment failed | %s | %s",
                name,
                file_path,
            )

    # ========================================================
    # SCREENSHOT ATTACHMENT
    # ========================================================

    @classmethod
    def attach_screenshot(cls, screenshot_path):

        if not cls.is_enabled():
            return

        if not cls.should_attach_screenshots():
            return

        cls._attach_file(
            file_path=screenshot_path,
            name="Failure Screenshot",
            attachment_type=allure.attachment_type.PNG,
        )

    # ========================================================
    # PAGE SOURCE ATTACHMENT
    # ========================================================

    @classmethod
    def attach_page_source(cls, page_source_path):

        if not cls.is_enabled():
            return

        if not cls.should_attach_page_source():
            return

        cls._attach_file(
            file_path=page_source_path,
            name="Failure Page Source",
            attachment_type=allure.attachment_type.XML,
        )

    # ========================================================
    # COMMON FAILURE EVIDENCE ATTACHMENT
    # ========================================================

    @classmethod
    def attach_failure_evidence(cls, report):

        if not cls.is_enabled():
            return

        artifacts = (
            getattr(
                report,
                "failure_artifacts",
                {},
            )
            or {}
        )

        cls.attach_screenshot(artifacts.get("screenshot"))

        cls.attach_page_source(artifacts.get("page_source"))

    # ========================================================
    # EXECUTION RECORDING ATTACHMENT
    # ========================================================

    @classmethod
    def attach_recording(cls, recording_path):

        if not cls.is_enabled():
            return

        if not cls.should_attach_recordings():
            return

        cls._attach_file(
            file_path=recording_path,
            name="Execution Recording",
            attachment_type=allure.attachment_type.MP4,
        )
