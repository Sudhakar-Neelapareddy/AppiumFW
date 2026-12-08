import pytest

from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.sell_page import SellPage
from pages.smartwatch_condition_page import SmartwatchConditionPage
from pages.smartwatch_product_page import SmartwatchProductPage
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
    pytest.mark.test_case_id(id="TC_005"),
]


logger = get_logger("test_sell_smartwatch")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_005",
        required_fields=[
            "series_name",
            "model_name",
            "watch_switches_on",
            "watch_age",
            "charger_available",
            "strap_available",
            "box_available",
            "gst_bill_available",
        ],
    ),
)
def test_sell_smartwatch(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL SMARTWATCH TEST STARTED ==========")

    # ==============================
    # Page Object Initialization
    # ==============================

    home_page = HomePage(driver)

    sell_page = SellPage(driver)

    product_page = SmartwatchProductPage(driver)

    exact_value_page = ExactValuePage(driver)

    condition_page = SmartwatchConditionPage(driver)

    # ==============================
    # Test Data
    # ==============================

    series_name = dataset["series_name"]

    model_name = dataset["model_name"]

    watch_switches_on = dataset["watch_switches_on"]

    watch_age = dataset["watch_age"]

    charger_available = dataset["charger_available"]

    strap_available = dataset["strap_available"]

    box_available = dataset["box_available"]

    gst_bill_available = dataset["gst_bill_available"]

    # ==============================
    # 1. Home Page
    # ==============================

    home_page.click_sell()

    # ==============================
    # 2. Sell Page
    # ==============================

    assert sell_page.is_sell_page_displayed(), "Sell Page is not displayed"

    logger.info("Sell Page displayed successfully")

    sell_page.click_sell_smartwatch()

    # ==============================
    # 3. Brand Selection
    # ==============================

    assert product_page.is_brand_page_displayed(), "Smartwatch Brands Page is not displayed"

    logger.info("Smartwatch Brands Page displayed successfully")

    product_page.select_apple_brand()

    # ==============================
    # 4. Series Selection
    # ==============================

    assert product_page.is_product_page_displayed(), "Smartwatch Product Page is not displayed"

    assert product_page.is_series_displayed(), "Smartwatch Series Page is not displayed"

    product_page.select_series(series_name)

    # ==============================
    # 5. Model Selection
    # ==============================

    product_page.select_model(model_name)

    # ==============================
    # 6. Exact Value Page
    # ==============================

    assert exact_value_page.is_exact_value_page_displayed(), "Exact Value Page is not displayed"

    logger.info("Exact Value Page displayed successfully")

    exact_value_page.click_get_exact_value()

    # ==============================
    # 7. Device Details
    # ==============================

    assert condition_page.is_device_details_displayed(), "Device Details Page is not displayed"

    logger.info("Device Details Page displayed successfully")

    condition_page.select_switch_on(watch_switches_on)

    # ==============================
    # 8. Functional Problems
    # ==============================

    assert condition_page.is_functional_problems_displayed(), (
        "Functional Problems Page is not displayed"
    )

    logger.info("Functional Problems Page displayed successfully")

    condition_page.skip_functional_problems()

    # ==============================
    # 9. Screen Condition
    # ==============================

    assert condition_page.is_screen_condition_displayed(), "Screen Condition Page is not displayed"

    logger.info("Screen Condition Page displayed successfully")

    condition_page.select_screen_flawless()

    # ==============================
    # 10. Physical Condition
    # ==============================

    assert condition_page.is_physical_condition_displayed(), (
        "Physical Condition Page is not displayed"
    )

    logger.info("Physical Condition Page displayed successfully")

    condition_page.select_physical_flawless()

    # ==============================
    # 11. Accessories
    # ==============================

    assert condition_page.is_accessories_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    condition_page.select_accessories(
        charger=charger_available,
        strap=strap_available,
        box=box_available,
        gst_bill=gst_bill_available,
    )

    condition_page.click_continue()

    # ==============================
    # 12. Smartwatch Age
    # ==============================

    assert condition_page.is_age_page_displayed(), "Smartwatch Age Page is not displayed"

    logger.info("Smartwatch Age Page displayed successfully")

    condition_page.select_watch_age(watch_age)

    # ==============================
    # 13. Final Screenshot
    # ==============================

    assert ArtifactManager.capture_final_screenshot(driver, "sell_smartwatch"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL SMARTWATCH ACTIONS COMPLETED ==========")
