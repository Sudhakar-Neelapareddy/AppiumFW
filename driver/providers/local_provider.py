from appium import webdriver

from config.config_reader import config
from driver.capabilities import get_android_capabilities
from driver.device_manager import get_android_version, resolve_launcher_activity
from driver.providers.base_provider import BaseDriverProvider
from utils.application_assets import get_local_apk
from utils.logger import get_logger

logger = get_logger("LocalDriverProvider")


def build_driver_options(
    *,
    device_id=None,
    ports=None,
):
    device_name = device_id if device_id is not None else config.get("android", "device_name")

    platform_version = (
        get_android_version(device_id)
        if device_id is not None
        else config.get("android", "platform_version")
    )

    app_package = config.get("android", "app_package")
    app_activity = config.get("android", "app_activity")

    if app_activity.strip().lower() == "auto":
        app_activity = resolve_launcher_activity(device_name, app_package)

    logger.info("Launcher activity: %s", app_activity)
    logger.info("Device: %s", device_name)
    logger.info("Android version: %s", platform_version)
    logger.info("Application package: %s", app_package)

    options = get_android_capabilities(
        device_name=device_name,
        platform_version=platform_version,
        app_package=app_package,
        app_activity=app_activity,
        **(ports or {}),
    )

    apk = get_local_apk()
    if apk is not None:
        options.app = str(apk)

    options.no_reset = config.get_boolean("android", "no_reset")

    options.new_command_timeout = config.get_int("timeouts", "new_command_timeout")

    return options


class LocalDriverProvider(BaseDriverProvider):
    def create_driver(
        self,
        *,
        device_id=None,
        ports=None,
        worker_id="master",
        test_name=None,
    ):
        driver = None

        logger.info(
            "Initializing local driver | Worker: %s",
            worker_id,
        )

        try:
            if config.get_boolean("parallel", "enabled") and (not device_id or not ports):
                raise RuntimeError(
                    "Parallel execution requires an assigned device and session ports"
                )

            app_package = config.get("android", "app_package")

            server_url = config.get("appium", "server_url")

            logger.info("Appium server URL: %s", server_url)

            logger.info(
                "Worker: %s | Assigned ports: %s",
                worker_id,
                ports,
            )

            options = build_driver_options(
                device_id=device_id,
                ports=ports,
            )

            driver = webdriver.Remote(
                command_executor=server_url,
                options=options,
            )

            driver.implicitly_wait(config.get_int("timeouts", "implicit_wait"))

            driver.activate_app(app_package)

            logger.info(
                "Local session created | Session ID: %s",
                driver.session_id,
            )

            logger.info(
                "Current package: %s",
                driver.current_package,
            )

            logger.info(
                "Current activity: %s",
                driver.current_activity,
            )

            return driver

        except Exception:
            logger.exception("Local driver initialization failed")

            if driver is not None:
                try:
                    driver.quit()
                except Exception:
                    logger.exception("Local driver cleanup failed")

            raise
