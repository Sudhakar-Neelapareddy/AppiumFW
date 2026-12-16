import pytest

from pages.proverbial.home_page import ProverbialHomePage

pytestmark = [
    pytest.mark.mobile,
    pytest.mark.smoke,
    pytest.mark.sanity,
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.positive,
    pytest.mark.home,
    pytest.mark.critical,
]


@pytest.mark.test_case_id(id="PRV_TC001")
def test_welcome_message(prepared_application):
    assert prepared_application.current_package == "com.lambdatest.proverbial"
    ProverbialHomePage(prepared_application).assert_welcome()
