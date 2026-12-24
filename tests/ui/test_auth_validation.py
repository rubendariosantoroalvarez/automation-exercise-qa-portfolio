import pytest
from pages.auth import Auth
from support.negative_auth import submit_negative_once, negative_field_invalid

pytestmark = [pytest.mark.live, pytest.mark.ui]


def test_ui_009_login_and_signup_forms(driver):
    page = Auth(driver).open()
    assert "Login to your account" in page.text(".login-form h2")
    assert "New User Signup" in page.text(".signup-form h2")
    assert page.visible(Auth.LOGIN_PASSWORD).get_attribute("type") == "password"


@pytest.mark.stateful_auth
def test_ui_010_invalid_credentials(driver):
    page = submit_negative_once(Auth(driver).open(),"UI-010")
    assert "incorrect" in page.text(".login-form p").lower()
    assert not page.exists(".shop-menu a[href='/logout']")


@pytest.mark.stateful_auth
@pytest.mark.parametrize("case,field", [
    pytest.param("UI-011",Auth.LOGIN_PASSWORD,id="UI-011-missing-password"),
    pytest.param("UI-012",Auth.LOGIN_EMAIL,id="UI-012-missing-email"),
    pytest.param("UI-013",Auth.LOGIN_EMAIL,id="UI-013-malformed-email"),
])
def test_login_client_validation(driver,case,field):
    page=submit_negative_once(Auth(driver).open(),case)
    assert negative_field_invalid(page,field)
    assert not page.exists(".shop-menu a[href='/logout']")


@pytest.mark.stateful_auth
@pytest.mark.parametrize("case,field", [
    pytest.param("UI-014",Auth.SIGNUP_NAME,id="UI-014-missing-name"),
    pytest.param("UI-015",Auth.SIGNUP_EMAIL,id="UI-015-malformed-signup-email"),
])
def test_signup_client_validation(driver,case,field):
    page=submit_negative_once(Auth(driver).open(),case)
    assert negative_field_invalid(page,field)
    assert not page.exists("[data-qa='create-account']")
