import pytest

from pages.ac_condition_page import ACConditionPage
from pages.ac_product_page import ACProductPage
from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from utils.artifact_manager import ArtifactManager
from utils.logger import get_logger
from utils.parameterization import load_test_parameters

pytestmark = [
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.e2e,
    pytest.mark.positive,
    pytest.mark.mobile,
    pytest.mark.sell,
    pytest.mark.medium,
    pytest.mark.test_case_id(id="TC_010"),
]


logger = get_logger("test_sell_ac")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters("TC_010"),
)
def test_sell_ac(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL AC TEST STARTED ==========")

    # ==============================
    # Page Object Initialization
    # ==============================

    home_page = HomePage(driver)

    product_page = ACProductPage(driver)

    exact_value_page = ExactValuePage(driver)

    condition_page = ACConditionPage(driver)

    # ==============================
    # 1. Home Page Validation
    # ==============================

    assert home_page.is_home_page_displayed(), "Home Page is not displayed"

    logger.info("Home Page displayed successfully")

    # ==============================
    # 2. Expand Selling Options
    # ==============================

    product_page.click_more()

    # ==============================
    # 3. Select Sell AC
    # ==============================

    product_page.click_sell_ac()

    # ==============================
    # 4. Brand Selection
    # ==============================

    assert product_page.is_brand_page_displayed(), "AC Brands Page is not displayed"

    logger.info("Brands Page displayed successfully")

    product_page.select_hitachi_brand()

    # ==============================
    # 5. Product Selection
    # ==============================

    assert product_page.is_product_page_displayed(), "AC Products Page is not displayed"

    logger.info("Products Page displayed successfully")

    product_page.select_hitachi_split()

    # ==============================
    # 6. Exact Value Page
    # ==============================

    assert exact_value_page.is_exact_value_page_displayed(), "Exact Value Page is not displayed"

    logger.info("Exact Value Page displayed successfully")

    exact_value_page.click_get_exact_value()

    # ==============================
    # 7. Device Details Questions
    # ==============================

    assert condition_page.is_device_details_displayed(), "Device Details Page is not displayed"

    logger.info("Device Details Page displayed successfully")

    condition_page.complete_device_details()

    # ==============================
    # 8. Continue
    # ==============================

    condition_page.click_continue()

    # ==============================
    # 9. AC Age Selection
    # ==============================

    assert condition_page.is_ac_age_page_displayed(), "AC Age Page is not displayed"

    logger.info("AC Age Page displayed successfully")

    condition_page.select_ac_age()

    # ==============================
    # 10. Final Screenshot
    # ==============================

    assert ArtifactManager.capture_final_screenshot(driver, "sell_ac"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL AC ACTIONS COMPLETED ==========")
