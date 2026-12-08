import pytest

from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.washing_machine_condition_page import WashingMachineConditionPage
from pages.washing_machine_product_page import WashingMachineProductPage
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
    pytest.mark.test_case_id(id="TC_008"),
]


logger = get_logger("test_sell_washing_machine")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters("TC_008", required_fields=["model_name", "machine_age"]),
)
def test_sell_washing_machine(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL WASHING MACHINE TEST STARTED ==========")

    # ==============================
    # Page Object Initialization
    # ==============================

    home_page = HomePage(driver)

    product_page = WashingMachineProductPage(driver)

    exact_value_page = ExactValuePage(driver)

    condition_page = WashingMachineConditionPage(driver)

    # ==============================
    # Test Data
    # ==============================

    model_name = dataset["model_name"]

    machine_age = dataset["machine_age"]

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
    # 3. Select Sell Washing Machine
    # ==============================

    product_page.click_sell_washing_machine()

    # ==============================
    # 4. Brand Selection
    # ==============================

    assert product_page.is_brand_page_displayed(), "Washing Machine Brands Page is not displayed"

    logger.info("Brands Page displayed successfully")

    product_page.select_bosch_brand()

    # ==============================
    # 5. Product Selection
    # ==============================

    assert product_page.is_product_page_displayed(), "Washing Machine Product Page is not displayed"

    logger.info("Product Page displayed successfully")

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
    # 9. Washing Machine Age
    # ==============================

    assert condition_page.is_age_page_displayed(), "Washing Machine Age Page is not displayed"

    logger.info("Washing Machine Age Page displayed successfully")

    condition_page.select_machine_age(machine_age)

    # ==============================
    # 10. Final Screenshot
    # ==============================

    assert ArtifactManager.capture_final_screenshot(driver, "sell_washing_machine"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL WASHING MACHINE ACTIONS COMPLETED ==========")
