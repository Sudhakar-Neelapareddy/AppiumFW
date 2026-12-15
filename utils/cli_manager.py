from utils.suite_manager import SUITES


class CLIManager:
    @staticmethod
    def register_options(parser):

        group = parser.getgroup(
            "AppiumFW",
            "Mobile Automation Framework Options",
        )

        group.addoption("--suite", choices=SUITES, default=None, help="Select an active test suite")

        group.addoption(
            "--app",
            action="store",
            default=None,
            help="Application profile name",
        )

        group.addoption(
            "--env",
            action="store",
            choices=["qa", "staging"],
            default=None,
            help="Execution environment",
        )

        group.addoption(
            "--device",
            action="store",
            default=None,
            help="Android device name or ADB serial",
        )

        group.addoption(
            "--appium-url",
            action="store",
            default=None,
            help="Appium server URL",
        )

        group.addoption(
            "--platform-version",
            action="store",
            default=None,
            help="Android platform version",
        )

        group.addoption(
            "--recording",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable screen recording",
        )

        group.addoption(
            "--recording-retain",
            action="store",
            choices=["all", "failed", "none"],
            default=None,
            help="Screen recording retention policy",
        )

        group.addoption(
            "--data-source",
            action="store",
            choices=["json", "excel"],
            default=None,
            help="External test data source",
        )

        group.addoption(
            "--restart-app",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Restart application before each test",
        )

        group.addoption(
            "--excel-report",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable Excel reporting",
        )

        group.addoption(
            "--json-report",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable JSON reporting",
        )

        group.addoption(
            "--framework-log-level",
            action="store",
            choices=[
                "DEBUG",
                "INFO",
                "WARNING",
                "ERROR",
                "CRITICAL",
            ],
            default=None,
            help="Framework logging level",
        )
        group.addoption(
            "--retry",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable automatic test retries",
        )

        group.addoption(
            "--retry-count",
            action="store",
            type=int,
            default=None,
            help="Maximum number of retries",
        )

        group.addoption(
            "--retry-delay",
            action="store",
            type=int,
            default=None,
            help="Delay between retry attempts",
        )

        group.addoption(
            "--html-report",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable HTML reporting",
        )

        group.addoption(
            "--allure-report",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable Allure reporting",
        )

        group.addoption(
            "--allure-clean",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Clean previous Allure results",
        )

        group.addoption(
            "--parallel",
            action="store",
            choices=["true", "false"],
            default=None,
            help="Enable or disable parallel execution",
        )

        group.addoption(
            "--workers",
            action="store",
            type=int,
            default=None,
            help="Number of parallel execution workers",
        )

        group.addoption(
            "--device-selection",
            action="store",
            choices=["manual", "auto"],
            default=None,
            help="Android device selection mode",
        )

        group.addoption(
            "--device-ids",
            action="store",
            default=None,
            help="Comma-separated Android device IDs",
        )

        group.addoption(
            "--provider",
            action="store",
            choices=["local", "lambdatest"],
            default=None,
            help="Select local or LambdaTest execution provider",
        )

    @staticmethod
    def get_overrides(pytest_config):

        option_mapping = {
            "--app": ("framework", "application"),
            "--env": ("framework", "environment"),
            "--device": ("android", "device_name"),
            "--appium-url": ("appium", "server_url"),
            "--platform-version": (
                "android",
                "platform_version",
            ),
            "--recording": ("recording", "enabled"),
            "--recording-retain": ("recording", "retain"),
            "--data-source": ("test_data", "source"),
            "--restart-app": (
                "lifecycle",
                "restart_before_test",
            ),
            "--excel-report": ("excel", "report_enabled"),
            "--json-report": ("json", "report_enabled"),
            "--framework-log-level": ("framework", "log_level"),
            "--retry": ("retry", "enabled"),
            "--retry-count": ("retry", "max_retries"),
            "--retry-delay": ("retry", "retry_delay"),
            "--html-report": ("html", "report_enabled"),
            "--allure-report": (
                "allure",
                "report_enabled",
            ),
            "--allure-clean": (
                "allure",
                "clean_results",
            ),
            "--parallel": ("parallel", "enabled"),
            "--workers": ("parallel", "workers"),
            "--device-selection": (
                "parallel",
                "device_selection",
            ),
            "--device-ids": (
                "parallel",
                "device_ids",
            ),
        }

        overrides = {}

        for option, config_key in option_mapping.items():
            value = pytest_config.getoption(option)

            if value is not None:
                overrides[config_key] = value

        return overrides
