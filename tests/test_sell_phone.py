import pytest

from pages.brands_page import BrandsPage
from pages.device_details_page import DeviceDetailsPage
from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.model_page import ModelPage
from pages.sell_page import SellPage
from pages.variant_page import VariantPage
from utils.artifact_manager import ArtifactManager
from utils.logger import get_logger
from utils.parameterization import load_test_parameters

pytestmark = [
    pytest.mark.smoke,
    pytest.mark.sanity,
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.e2e,
    pytest.mark.positive,
    pytest.mark.mobile,
    pytest.mark.sell,
    pytest.mark.critical,
    pytest.mark.test_case_id(id="TC_002"),
]


logger = get_logger("test_sell_phone")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_002",
        required_fields=[
            "model_name",
            "storage_variant",
            "device_answers",
            "esim_type",
            "damages",
            "original_box_available",
            "mobile_age",
        ],
    ),
)
def test_sell_phone(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL PHONE TEST STARTED ==========")

    # Page Object Initialization

    home_page = HomePage(driver)
    sell_page = SellPage(driver)
    brands_page = BrandsPage(driver)
    model_page = ModelPage(driver)
    variant_page = VariantPage(driver)
    exact_value_page = ExactValuePage(driver)
    device_details_page = DeviceDetailsPage(driver)

    # Test Data

    model_name = dataset["model_name"]
    storage_variant = dataset["storage_variant"]

    device_answers = dataset["device_answers"]

    esim_type = dataset["esim_type"]
    damages = dataset["damages"]
    original_box_available = dataset["original_box_available"]
    mobile_age = dataset["mobile_age"]

    # 1. Home Page

    home_page.click_sell()

    # 2. Sell Page

    assert sell_page.is_sell_page_displayed(), "Sell Page is not displayed"

    logger.info("Sell Page displayed successfully")

    sell_page.click_sell_phone()

    # 3. Brands Page

    assert brands_page.is_brands_page_displayed(), "Brands Page is not displayed"

    logger.info("Brands Page displayed successfully")

    brands_page.click_apple()

    # 4. Model Page

    model_page.select_model(model_name)

    # 5. Variant Page

    assert variant_page.is_variant_page_displayed(storage_variant), (
        "Expected storage variant is not displayed"
    )

    logger.info("Variant Page displayed successfully")

    variant_page.select_variant(storage_variant)

    # 6. Exact Value Page

    assert exact_value_page.is_exact_value_page_displayed(), "Exact Value Page is not displayed"

    logger.info("Exact Value Page displayed successfully")

    exact_value_page.click_get_exact_value()

    # 7. Device Details Page

    assert device_details_page.is_device_details_page_displayed(), (
        "Device Details Page is not displayed"
    )

    logger.info("Device Details Page displayed successfully")

    device_details_page.complete_device_details(device_answers)

    # 8. eSIM Selection

    device_details_page.select_esim(esim_type)

    device_details_page.click_continue_device_details()

    # Screen/Body Defects Page

    assert device_details_page.is_screen_body_defects_page_displayed(), (
        "Screen/Body Defects Page is not displayed"
    )

    logger.info("Screen/Body Defects Page displayed successfully")

    device_details_page.click_continue_screen_body_defects()
    # 9. Functional or Physical Problems Page

    assert device_details_page.is_damages_page_displayed(), "Device Damages Page is not displayed"

    logger.info("Device Damages Page displayed successfully")

    device_details_page.select_device_damages(damages)

    device_details_page.click_continue_damages()

    # 10. Accessories Page

    assert device_details_page.is_original_box_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    device_details_page.select_original_box(original_box_available)

    device_details_page.click_continue()

    # 11. Mobile Age Page

    assert device_details_page.is_mobile_age_page_displayed(), "Mobile Age Page is not displayed"

    logger.info("Mobile Age Page displayed successfully")

    device_details_page.select_mobile_age(mobile_age)

    # 12. Capture Final Screen

    assert ArtifactManager.capture_final_screenshot(driver, "sell_phone"), (
        "Failed to capture screenshot"
    )

    logger.info("Screenshot captured successfully")

    logger.info("\n========== SELL PHONE ACTIONS COMPLETED ==========")
