import pytest

from pages.exact_value_page import ExactValuePage
from pages.gaming_console_condition_page import GamingConsoleConditionPage
from pages.gaming_console_product_page import GamingConsoleProductPage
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
    pytest.mark.test_case_id(id="TC_009"),
]


logger = get_logger("test_sell_gaming_console")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters("TC_009", required_fields=["model_name", "console_age"]),
)
def test_sell_gaming_console(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL GAMING CONSOLE TEST STARTED ==========")

    # ==============================
    # Page Object Initialization
    # ==============================

    home_page = HomePage(driver)

    product_page = GamingConsoleProductPage(driver)

    exact_value_page = ExactValuePage(driver)

    condition_page = GamingConsoleConditionPage(driver)

    # ==============================
    # Test Data
    # ==============================

    model_name = dataset["model_name"]

    console_age = dataset["console_age"]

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
    # 3. Sell Gaming Consoles
    # ==============================

    product_page.click_sell_gaming_consoles()

    # ==============================
    # 4. Brand Selection
    # ==============================

    assert product_page.is_brand_page_displayed(), "Gaming Console Brands Page is not displayed"

    logger.info("Brands Page displayed successfully")

    product_page.select_sony_brand()

    # ==============================
    # 5. Product Selection
    # ==============================

    assert product_page.is_product_page_displayed(), "Gaming Console Products Page is not displayed"

    logger.info("Products Page displayed successfully")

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

    condition_page.select_switch_on_yes()

    # ==============================
    # 8. Functional Condition
    # ==============================

    assert condition_page.is_functional_condition_displayed(), (
        "Functional Condition Page is not displayed"
    )

    logger.info("Functional Condition Page displayed successfully")

    condition_page.click_continue()

    # ==============================
    # 9. Accessories
    # ==============================

    assert condition_page.is_accessories_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    condition_page.select_all_accessories()

    condition_page.click_continue()

    # ==============================
    # 10. Console Age
    # ==============================

    assert condition_page.is_console_age_page_displayed(), (
        "Gaming Console Age Page is not displayed"
    )

    logger.info("Gaming Console Age Page displayed successfully")

    condition_page.select_console_age(console_age)

    # ==============================
    # 11. Game CDs
    # ==============================

    assert condition_page.is_game_cds_page_displayed(), "Game CDs Page is not displayed"

    logger.info("Game CDs Page displayed successfully")

    condition_page.click_continue()

    # ==============================
    # 12. Physical Condition
    # ==============================

    assert condition_page.is_physical_condition_displayed(), (
        "Physical Condition Page is not displayed"
    )

    logger.info("Physical Condition Page displayed successfully")

    condition_page.select_flawless()

    # ==============================
    # 13. Final Screenshot
    # ==============================

    assert ArtifactManager.capture_final_screenshot(driver, "sell_gaming_console"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final screenshot captured successfully")

    logger.info("\n========== SELL GAMING CONSOLE ACTIONS COMPLETED ==========")
