import pytest
from pages.home import Home
from pages.auth import Auth
from pages.base import Page

pytestmark = [pytest.mark.ui, pytest.mark.live]


def test_ui_001_home_heading(driver):
    home = Home(driver).open()
    assert "Automation" in driver.title
    assert home.visible("#slider").is_displayed()
    assert len(home.featured_names()) > 0


@pytest.mark.parametrize("path,selector,expected", [
    pytest.param("/products", ".features_items .title", "ALL PRODUCTS", id="UI-002-products"),
    pytest.param("/view_cart", "#empty_cart", "Cart is empty", id="UI-003-empty-cart"),
    pytest.param("/login", ".login-form h2", "Login to your account", id="UI-004-login"),
    pytest.param("/test_cases", ".title", "TEST CASES", id="UI-005-test-cases"),
    pytest.param("/api_list", ".title", "APIS LIST FOR PRACTICE", id="UI-006-api-docs"),
    pytest.param("/contact_us", ".contact-form h2", "GET IN TOUCH", id="UI-007-contact-form-read-only"),
])
def test_navigation_from_home(driver, path, selector, expected):
    page = Home(driver).open().nav(path).wait_path(path)
    assert expected.casefold() in page.text(selector).casefold()


def test_ui_008_featured_product_matches_detail(driver):
    from pages.catalog import Detail, price_value
    name, price = Home(driver).open().first_featured_details()
    detail = Detail(driver).details()
    assert detail["name"] == name
    assert detail["price"] == price_value(price)
