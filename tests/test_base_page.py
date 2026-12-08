from unittest.mock import Mock

import pytest

from pages.base_page import BasePage
from utils.logger import get_logger

pytestmark = [pytest.mark.framework]

logger = get_logger("test_base_page")


def test_base_page_initialization():

    mock_driver = Mock()

    page = BasePage(mock_driver)

    assert page.driver is mock_driver

    assert page.wait is not None

    logger.info("BasePage initialized successfully!")
