import pytest
from pages.auth import Auth
from pages.cart import Cart, Checkout
from pages.catalog import Detail

pytestmark = [pytest.mark.live, pytest.mark.ui, pytest.mark.write]


def test_ui_059_registration_enter_account_information(driver,owned_account):
    # Uses a unique synthetic address but stops before submitting account creation.
    account = owned_account
    page = Auth(driver).open().signup_start(account.name,account.email)
    assert "ENTER ACCOUNT INFORMATION" in page.text(".login-form").upper()
    driver.qa_owned_ui_session.observe_registration_surface(page)


def login_owned(driver, owned_account):
    page = Auth(driver).open().login(owned_account.email,owned_account.password)
    driver.qa_owned_ui_session.assert_owned_login_ui(page)
    return page


def test_ui_060_valid_login(driver,owned_account):
    page = login_owned(driver,owned_account)
    assert page.visible(".shop-menu a[href='/logout']").is_displayed()
    driver.qa_owned_ui_session.confirm_identity_post(page)


def test_ui_061_logout(driver,owned_account):
    page = login_owned(driver,owned_account).logout()
    assert "Login to your account" in page.text(".login-form h2")
    driver.qa_owned_ui_session.confirm_logout(page)
    driver.qa_owned_ui_session.confirm_identity_post(page)


def test_ui_062_wrong_password_known_account(driver,owned_account):
    page = Auth(driver).open().login(owned_account.email,"Wrong-"+owned_account.password)
    assert "incorrect" in page.text(".login-form p").lower()
    driver.qa_owned_ui_session.confirm_anonymous_effect(page,"/login")
    driver.qa_owned_ui_session.confirm_identity_post(page)


def test_ui_063_duplicate_signup_own_email(driver,owned_account):
    page = Auth(driver).open().signup_start(owned_account.name,owned_account.email)
    assert "already exist" in page.text(".signup-form p").lower()
    driver.qa_owned_ui_session.confirm_anonymous_effect(page,"/signup")
    driver.qa_owned_ui_session.confirm_identity_post(page)


def checkout_owned(driver, account):
    page=login_owned(driver,account)
    driver.qa_owned_ui_session.prepare_owned_cart(Cart(driver),page)
    detail = Detail(driver).open(1)
    expected = detail.details()
    detail.quantity(2).add().view_cart()
    cart = Cart(driver).wait_item(1)
    assert cart.items()[0].total == expected["price"]*2
    cart.proceed().wait_path("/checkout")
    driver.qa_owned_ui_session.confirm_owned_checkout(cart)
    return Checkout(driver),expected


def test_ui_064_checkout_address_and_order_summary(driver,owned_account):
    checkout,expected = checkout_owned(driver,owned_account)
    for selector in ("#address_delivery","#address_invoice"):
        text=checkout.text(selector)
        if not (owned_account.address1 in text and owned_account.city in text):
            pytest.fail("Owned synthetic address mismatch; values withheld",pytrace=False)
    assert expected["name"] in checkout.text("#cart_info")
    assert str(expected["price"]*2) in checkout.text(".cart_total_price")


def test_ui_065_checkout_payment_entry_visible_without_submit(driver,owned_account):
    checkout,_ = checkout_owned(driver,owned_account)
    entry=checkout.payment_entry()
    assert entry.is_displayed() and entry.is_enabled()
    assert "Place Order" in entry.text
    # Do not activate Place Order: its backend effect is not established. No card data or payment.


def test_ui_066_register_and_delete_synthetic_user(driver,owned_account):
    # Recovery record and private scope already prepared by fixture before signup.
    owner=driver.qa_owned_ui_session
    page=Auth(driver).open().signup_start(owned_account.name,owned_account.email)
    page.complete_registration(owned_account)
    page.wait_text("[data-qa='account-created']","ACCOUNT CREATED")
    owner.confirm_ui_creation(driver)
    page.click("[data-qa='continue-button']")
    owner.assert_owned_login_ui(page)
    page.nav("/delete_account")
    page.wait_text("[data-qa='account-deleted']","ACCOUNT DELETED")
    owner.confirm_ui_deletion_response()
    page.open().login(owned_account.email,owned_account.password)
    assert "incorrect" in page.text(".login-form p").lower()
    # Fixture verifies API login404 and detail404 before private record retirement.
