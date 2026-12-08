from config.config_reader import config
from utils.exceptions import ConfigurationError
from utils.logger import get_logger, get_worker_id

logger = get_logger("RetryManager")


class RetryManager:
    @staticmethod
    def is_enabled():

        return config.get_boolean(
            "retry",
            "enabled",
        )

    @staticmethod
    def get_max_retries():

        max_retries = config.get_int(
            "retry",
            "max_retries",
        )

        if not 0 <= max_retries <= 3:
            raise ConfigurationError(
                message="Retry count must be between 0 and 3",
                operation="Retry configuration",
            )

        return max_retries

    @staticmethod
    def get_retry_delay():

        retry_delay = config.get_int(
            "retry",
            "retry_delay",
        )

        if retry_delay < 0:
            raise ConfigurationError(
                message="Retry delay cannot be negative",
                operation="Retry configuration",
            )

        return retry_delay

    @staticmethod
    def fail_on_flaky():

        return config.get_boolean(
            "retry",
            "fail_on_flaky",
        )

    @classmethod
    def validate_configuration(cls):

        cls.is_enabled()

        cls.get_max_retries()

        cls.get_retry_delay()

        cls.fail_on_flaky()

        logger.info("Retry configuration validated successfully")

        return True

    @classmethod
    def get_retry_configuration(cls):

        return {
            "enabled": cls.is_enabled(),
            "max_retries": cls.get_max_retries(),
            "retry_delay": cls.get_retry_delay(),
            "fail_on_flaky": cls.fail_on_flaky(),
        }

    @staticmethod
    def get_retryable_exceptions():

        return [
            r"\bStaleElementReferenceException\b",
            r"\bInvalidSessionIdException\b",
            r"\bConnectionResetError\b",
            r"\bConnectionRefusedError\b",
            r"\bReadTimeoutError\b",
            r"\bProtocolError\b",
        ]

    @classmethod
    def validate_parallel_compatibility(
        cls,
        pytest_config,
    ):

        parallel_enabled = config.get_boolean(
            "parallel",
            "enabled",
        )

        if not parallel_enabled:
            return True

        if not pytest_config.pluginmanager.hasplugin("xdist"):
            raise ConfigurationError(
                message=("pytest-xdist plugin is required for parallel execution"),
                operation="Parallel retry configuration",
            )

        logger.info(
            "Parallel retry compatibility validated | Worker: %s",
            get_worker_id(),
        )

        return True

    @classmethod
    def configure_pytest(cls, pytest_config):

        if not pytest_config.pluginmanager.hasplugin("rerunfailures"):
            raise ConfigurationError(
                message=("pytest-rerunfailures plugin is required"),
                operation="Retry configuration",
            )

        cls.validate_configuration()

        cls.validate_parallel_compatibility(pytest_config)

        settings = cls.get_retry_configuration()

        enabled = settings["enabled"]

        retry_count = settings["max_retries"] if enabled else 0

        pytest_config.option.reruns = retry_count

        pytest_config.option.reruns_delay = settings["retry_delay"]

        pytest_config.option.only_rerun = cls.get_retryable_exceptions()

        pytest_config.option.rerun_except = [
            r"\bAssertionError\b",
            r"\bConfigurationError\b",
            r"\bTestDataError\b",
            r"\bInvalidSelectorException\b",
        ]

        pytest_config.option.fail_on_flaky = enabled and settings["fail_on_flaky"]

        logger.info(
            "Retry configuration | "
            "Worker: %s | "
            "Enabled: %s | "
            "Maximum retries: %s | "
            "Delay: %s seconds",
            get_worker_id(),
            enabled,
            retry_count,
            settings["retry_delay"],
        )
