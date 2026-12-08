import pytest

from config.config_reader import config
from utils.logger import get_logger

pytestmark = [pytest.mark.framework]

logger = get_logger("test_config")


def test_config_reader():

    logger.info("Environment: %s", config.get("framework", "environment"))

    logger.info("Appium URL: %s", config.get("appium", "server_url"))

    logger.info("Device: %s", config.get("android", "device_name"))

    logger.info("Package: %s", config.get("android", "app_package"))

    logger.info("Activity: %s", config.get("android", "app_activity"))

    logger.info("Explicit Wait: %s", config.get_int("timeouts", "explicit_wait"))

    logger.info("No Reset: %s", config.get_boolean("android", "no_reset"))
