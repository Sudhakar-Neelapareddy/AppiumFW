import pytest

from pages.home_page import HomePage
from utils.logger import get_logger
from utils.parameterization import load_test_parameters

pytestmark = [
    pytest.mark.smoke,
    pytest.mark.sanity,
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.positive,
    pytest.mark.mobile,
    pytest.mark.home,
    pytest.mark.critical,
    pytest.mark.test_case_id(id="TC_001"),
]


logger = get_logger("test_welcome_page")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters("TC_001"),
)
def test_welcome_page(cashify_home, dataset):

    home_page = HomePage(cashify_home)

    assert home_page.is_home_page_displayed()

    logger.info("Cashify Home Page displayed successfully")
