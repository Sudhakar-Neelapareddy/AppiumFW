from urllib.parse import urlparse

from config.config_reader import config
from utils.exceptions import ConfigurationError


class ConfigValidator:
    @staticmethod
    def validate(provider="local"):

        required_settings = [
            ("framework", "environment"),
            ("framework", "log_level"),
            ("appium", "server_url"),
            ("android", "device_name"),
            ("android", "platform_version"),
            ("android", "app_package"),
            ("android", "app_activity"),
            ("test_data", "source"),
        ]

        if provider == "lambdatest":
            required_settings = [
                (section, key)
                for section, key in required_settings
                if section not in ("android", "appium")
            ]

        for section, key in required_settings:
            value = config.get(section, key)

            if not value.strip():
                raise ConfigurationError(
                    message=(f"Empty configuration: [{section}] {key}"),
                    operation="Configuration validation",
                )

        if provider == "local":
            server_url = config.get(
                "appium",
                "server_url",
            )

            parsed_url = urlparse(server_url)

            if parsed_url.scheme not in ("http", "https") or not parsed_url.hostname:
                raise ConfigurationError(
                    message="Invalid Appium server URL",
                    operation="Configuration validation",
                )

        log_level = config.get(
            "framework",
            "log_level",
        ).upper()

        if log_level not in (
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        ):
            raise ConfigurationError(
                message=f"Invalid logging level: {log_level}",
                operation="Configuration validation",
            )

        data_source = config.get(
            "test_data",
            "source",
        ).lower()

        if data_source not in ("json", "excel"):
            raise ConfigurationError(
                message=f"Invalid test data source: {data_source}",
                operation="Configuration validation",
            )

        boolean_settings = [
            ("android", "no_reset"),
            ("recording", "enabled"),
            ("lifecycle", "restart_before_test"),
            ("excel", "report_enabled"),
            ("json", "report_enabled"),
        ]

        for section, key in boolean_settings:
            try:
                config.get_boolean(section, key)

            except ValueError as error:
                raise ConfigurationError(
                    message=(f"Invalid Boolean configuration: [{section}] {key}"),
                    operation="Configuration validation",
                ) from error

        return True
