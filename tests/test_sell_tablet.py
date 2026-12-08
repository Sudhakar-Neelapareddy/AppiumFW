import pytest

from pages.brands_page import BrandsPage
from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.sell_page import SellPage
from pages.tablet_condition_page import TabletConditionPage
from pages.tablet_product_page import TabletProductPage
from utils.artifact_manager import ArtifactManager
from utils.logger import get_logger
from utils.parameterization import load_test_parameters

pytestmark = [
    pytest.mark.sanity,
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.e2e,
    pytest.mark.positive,
    pytest.mark.mobile,
    pytest.mark.sell,
    pytest.mark.high,
    pytest.mark.test_case_id(id="TC_004"),
]


logger = get_logger("test_sell_tablet")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_004",
        required_fields=[
            "series_name",
            "model_name",
            "tablet_age",
            "original_charger",
            "original_box",
            "original_s_pen",
        ],
    ),
)
def test_sell_tablet(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL TABLET TEST STARTED ==========")

    # Page Object Initialization

    home_page = HomePage(driver)
    sell_page = SellPage(driver)
    brands_page = BrandsPage(driver)
    product_page = TabletProductPage(driver)
    exact_value_page = ExactValuePage(driver)
    condition_page = TabletConditionPage(driver)

    # Test Data

    series_name = dataset["series_name"]

    model_name = dataset["model_name"]

    tablet_age = dataset["tablet_age"]

    original_charger = dataset["original_charger"]
    original_box = dataset["original_box"]
    original_s_pen = dataset["original_s_pen"]

    # 1. Home Page

    home_page.click_sell()

    # 2. Sell Page

    assert sell_page.is_sell_page_displayed(), "Sell Page is not displayed"

    logger.info("Sell Page displayed successfully")

    sell_page.click_sell_tablet()

    # 3. Brand Selection

    assert brands_page.is_displayed(brands_page.SAMSUNG), "Samsung brand is not displayed"

    logger.info("Tablet Brands Page displayed successfully")

    brands_page.click_samsung()

    # 4. Tablet Series Selection

    assert product_page.is_product_page_displayed(), "Tablet Product Page is not displayed"

    assert product_page.is_series_displayed(), "Tablet Series Page is not displayed"

    product_page.select_series(series_name)

    # 5. Tablet Model Selection

    product_page.select_model(model_name)

    # 6. Exact Value Page

    assert exact_value_page.is_exact_value_page_displayed(), "Exact Value Page is not displayed"

    logger.info("Exact Value Page displayed successfully")

    exact_value_page.click_get_exact_value()

    # 7. Device Details

    assert condition_page.is_device_details_displayed(), "Device Details Page is not displayed"

    logger.info("Device Details Page displayed successfully")

    condition_page.select_device_details()

    condition_page.click_continue()

    # 8. Screen Questions and Conditions

    assert condition_page.is_screen_condition_displayed(), "Screen Condition Page is not displayed"

    logger.info("Screen Condition Page displayed successfully")

    condition_page.select_screen_conditions()

    condition_page.click_continue()

    # 9. Functional or Physical Problems

    assert condition_page.is_functional_problems_displayed(), (
        "Functional Problems Page is not displayed"
    )

    logger.info("Functional Problems Page displayed successfully")

    logger.info("Skipping functional and physical problems")

    condition_page.click_continue()

    # 10. Body Conditions

    assert condition_page.is_body_condition_displayed(), "Body Condition Page is not displayed"

    logger.info("Body Condition Page displayed successfully")

    condition_page.select_body_conditions()

    condition_page.click_continue()

    # 11. Accessories

    assert condition_page.is_accessories_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    condition_page.select_accessories(
        original_charger=original_charger, original_box=original_box, original_s_pen=original_s_pen
    )

    condition_page.click_continue()

    # 12. Tablet Age

    assert condition_page.is_age_page_displayed(), "Tablet Age Page is not displayed"

    logger.info("Tablet Age Page displayed successfully")

    condition_page.select_tablet_age(tablet_age)

    # 13. Final Screenshot

    assert ArtifactManager.capture_final_screenshot(driver, "sell_tablet"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL TABLET ACTIONS COMPLETED ==========")
