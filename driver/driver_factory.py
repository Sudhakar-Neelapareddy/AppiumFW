from appium import webdriver

from config.config_reader import config
from driver.capabilities import get_android_capabilities
from driver.device_manager import get_android_version
from utils.logger import get_logger

logger = get_logger("DriverFactory")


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

    options.no_reset = config.get_boolean("android", "no_reset")

    options.new_command_timeout = config.get_int("timeouts", "new_command_timeout")

    return options


def create_driver(
    *,
    device_id=None,
    ports=None,
    worker_id="master",
):

    logger.info(
        "Starting Appium driver initialization | Worker: %s",
        worker_id,
    )

    driver = None

    try:
        if config.get_boolean("parallel", "enabled") and (not device_id or not ports):
            raise RuntimeError("Parallel execution requires an assigned device and session ports")

        app_package = config.get("android", "app_package")

        server_url = config.get("appium", "server_url")

        logger.info(
            "Appium server URL: %s",
            server_url,
        )

        logger.info(
            "Worker: %s | Assigned ports: %s",
            worker_id,
            ports,
        )

        options = build_driver_options(
            device_id=device_id,
            ports=ports,
        )

        logger.info("Connecting to Appium server")

        driver = webdriver.Remote(
            command_executor=server_url,
            options=options,
        )

        logger.info(
            "Appium session created successfully | Worker: %s | Session ID: %s",
            worker_id,
            driver.session_id,
        )

        driver.implicitly_wait(config.get_int("timeouts", "implicit_wait"))

        logger.debug("Implicit wait configured successfully")

        logger.info(
            "Activating application: %s",
            app_package,
        )

        driver.activate_app(app_package)

        logger.info("Application activated successfully")

        logger.info(
            "Current package: %s",
            driver.current_package,
        )

        logger.info(
            "Current activity: %s",
            driver.current_activity,
        )

        logger.info(
            "Driver initialization completed | Worker: %s",
            worker_id,
        )

        return driver

    except Exception:
        logger.exception(
            "Driver initialization failed | Worker: %s",
            worker_id,
        )

        if driver is not None:
            try:
                logger.warning("Cleaning up partially initialized driver")

                driver.quit()

                logger.info("Driver cleanup completed successfully")

            except Exception:
                logger.exception("Failed to clean up Appium driver")

        raise
