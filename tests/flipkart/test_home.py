import pytest


@pytest.mark.mobile
@pytest.mark.smoke
@pytest.mark.test_case_id(id="FLIPKART_TC001")
def test_application_launch(prepared_application):
    assert prepared_application.current_package == 'com.flipkart.android'
