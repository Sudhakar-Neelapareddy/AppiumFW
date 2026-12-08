import pytest

from utils.logger import get_logger

pytestmark = [pytest.mark.framework]

logger = get_logger("test_driver")


def test_cashify_app_launch(driver):

    logger.info("App launched successfully!")

    logger.info("Session ID: %s", driver.session_id)

    logger.info("Current Package: %s", driver.current_package)

    logger.info("Current Activity: %s", driver.current_activity)
