import pytest

from pages.dslr_condition_page import DSLRConditionPage
from pages.dslr_product_page import DSLRProductPage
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
    pytest.mark.test_case_id(id="TC_007"),
]


logger = get_logger("test_sell_dslr")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters("TC_007", required_fields=["model_name"]),
)
def test_sell_dslr(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL DSLR CAMERA TEST STARTED ==========")

    # ==============================
    # Page Object Initialization
    # ==============================

    home_page = HomePage(driver)

    product_page = DSLRProductPage(driver)

    exact_value_page = ExactValuePage(driver)

    condition_page = DSLRConditionPage(driver)

    # ==============================
    # Test Data
    # ==============================

    model_name = dataset["model_name"]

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
    # 3. Select Sell DSLR Camera
    # ==============================

    product_page.click_sell_dslr()

    # ==============================
    # 4. Brand Selection
    # ==============================

    assert product_page.is_brand_page_displayed(), "DSLR Brands Page is not displayed"

    logger.info("DSLR Brands Page displayed successfully")

    product_page.select_sony_brand()

    # ==============================
    # 5. Product Selection
    # ==============================

    assert product_page.is_product_page_displayed(), "DSLR Product Page is not displayed"

    logger.info("DSLR Product Page displayed successfully")

    product_page.select_model(model_name)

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
    # 9. Final Screenshot
    # ==============================

    assert ArtifactManager.capture_final_screenshot(driver, "sell_dslr"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL DSLR CAMERA ACTIONS COMPLETED ==========")
