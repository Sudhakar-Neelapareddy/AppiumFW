import pytest

from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.tv_condition_page import TVConditionPage
from pages.tv_product_page import TVProductPage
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
    pytest.mark.test_case_id(id="TC_006"),
]


logger = get_logger("test_sell_tv")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_006",
        required_fields=[
            "model_name",
            "television_age",
            "original_remote",
            "power_cable",
            "default_stand",
            "original_box",
            "valid_bill",
        ],
    ),
)
def test_sell_tv(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL TV TEST STARTED ==========")

    # ==============================
    # Page Object Initialization
    # ==============================

    home_page = HomePage(driver)

    product_page = TVProductPage(driver)

    exact_value_page = ExactValuePage(driver)

    condition_page = TVConditionPage(driver)

    # ==============================
    # Test Data
    # ==============================

    model_name = dataset["model_name"]

    television_age = dataset["television_age"]

    original_remote = dataset["original_remote"]

    power_cable = dataset["power_cable"]

    default_stand = dataset["default_stand"]

    original_box = dataset["original_box"]

    valid_bill = dataset["valid_bill"]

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
    # 3. Select Sell TV
    # ==============================

    product_page.click_sell_tv()

    # ==============================
    # 4. Brand Selection
    # ==============================

    assert product_page.is_brand_page_displayed(), "TV Brands Page is not displayed"

    logger.info("TV Brands Page displayed successfully")

    product_page.select_sony_brand()

    # ==============================
    # 5. TV Model Selection
    # ==============================

    assert product_page.is_product_page_displayed(), "TV Product Page is not displayed"

    logger.info("TV Product Page displayed successfully")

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

    condition_page.click_continue()

    # ==============================
    # 8. Functional Condition
    # ==============================

    assert condition_page.is_functional_condition_displayed(), (
        "Functional Condition Page is not displayed"
    )

    logger.info("Functional Condition Page displayed successfully")

    condition_page.skip_functional_condition()

    # ==============================
    # 9. Accessories
    # ==============================

    assert condition_page.is_accessories_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    condition_page.select_accessories(
        remote=original_remote,
        power_cable=power_cable,
        default_stand=default_stand,
        original_box=original_box,
        valid_bill=valid_bill,
    )

    condition_page.click_continue()

    # ==============================
    # 10. Television Age
    # ==============================

    assert condition_page.is_age_page_displayed(), "Television Age Page is not displayed"

    logger.info("Television Age Page displayed successfully")

    condition_page.select_television_age(television_age)

    # ==============================
    # 11. Final Screenshot
    # ==============================

    assert ArtifactManager.capture_final_screenshot(driver, "sell_tv"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL TV ACTIONS COMPLETED ==========")
