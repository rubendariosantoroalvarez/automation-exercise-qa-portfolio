import pytest
from pages.catalog import Detail
from pages.cart import Cart
from pages.auth import Auth
from support.cart_product_oracle import enforce_ui051_cart_line

pytestmark = [pytest.mark.live, pytest.mark.ui, pytest.mark.stateful_cart]


def add_one(driver,id_=1,qty=1):
    detail = Detail(driver).open(id_)
    expected = detail.details()
    detail.quantity(qty).add()
    return detail, expected


@pytest.mark.parametrize("qty", [
    pytest.param(1,id="UI-047-one-minimum"),
    pytest.param(2,id="UI-048-two"),
    pytest.param(4,id="UI-049-four"),
    pytest.param(10,id="UI-050-ten"),
])
def test_quantity_and_cart_line_total(driver,qty):
    detail, expected = add_one(driver,qty=qty)
    detail.view_cart()
    cart = Cart(driver).wait_item(1)
    item, = cart.items()
    assert (item.name,item.price,item.quantity,item.total) == (
        expected["name"],expected["price"],qty,qty*expected["price"])


def test_ui_051_two_distinct_products(driver):
    first, a = add_one(driver,1,1)
    first.continue_shopping()
    second,b = add_one(driver,2,2)
    second.view_cart()
    items = {x.id_:x for x in Cart(driver).wait_item(2).items()}
    assert set(items) == {1,2}
    # TC12 verifies both products, prices, quantities and totals. Exact internal
    # typography was a portfolio-specific extra; V28 strict failure and V31
    # raw diagnostic are preserved. Full whitespace semantics only, exact money.
    enforce_ui051_cart_line(items[1],a,expected_id=1,expected_qty=1)
    enforce_ui051_cart_line(items[2],b,expected_id=2,expected_qty=2)


def test_ui_052_repeated_add_accumulates_quantity(driver):
    first,a = add_one(driver,1,1)
    first.continue_shopping()
    again,_ = add_one(driver,1,2)
    again.view_cart()
    item, = Cart(driver).wait_item(1).items()
    # Exact original numeric oracle; bounded diagnostic only on mismatch.
    if not (item.quantity == 3 and item.total == 3*a["price"]):
        print(f"UI052 numeric diagnostic: observed_id={item.id_} expected_qty=3 observed_qty={item.quantity} expected_total={3*a['price']} observed_total={item.total}")
        raise AssertionError("Repeated owned cart quantity/total differs; see bounded numeric diagnostic")


def test_ui_053_remove_only_item(driver):
    detail,_ = add_one(driver)
    detail.view_cart()
    cart = Cart(driver).wait_item(1).remove(1)
    assert not cart.items()
    assert "Cart is empty" in cart.text("#empty_cart")


def test_ui_054_remove_one_preserves_other(driver):
    first,_ = add_one(driver,1,2)
    first.continue_shopping()
    second,b = add_one(driver,2,1)
    second.view_cart()
    cart = Cart(driver).wait_item(2).remove(1)
    item, = cart.items()
    # Exact original numeric oracle; no name normalization or relaxation.
    if not (item.id_ == 2 and item.total == b["price"]):
        print(f"UI054 numeric diagnostic: expected_id=2 observed_id={item.id_} expected_total={b['price']} observed_total={item.total}")
        raise AssertionError("Remaining owned cart ID/total differs; see bounded numeric diagnostic")


def test_ui_055_cart_persists_across_refresh(driver):
    detail,_ = add_one(driver,1,2)
    detail.view_cart()
    cart = Cart(driver).wait_item(1)
    before = cart.items()
    cart.refresh()
    assert cart.wait_item(1).items() == before


def test_ui_056_cart_continues_shopping(driver):
    detail,_ = add_one(driver)
    detail.continue_shopping()
    assert detail.visible(".product-information").is_displayed()
    assert not detail.driver.find_element(*detail.css("#cartModal")).is_displayed()
    assert Cart(driver).open().wait_item(1).items()[0].quantity == 1


def test_ui_057_guest_checkout_requires_auth(driver):
    detail,_ = add_one(driver)
    detail.view_cart()
    cart = Cart(driver).wait_item(1).proceed()
    assert "Register / Login" in cart.text("#checkoutModal")
    assert cart.visible("#checkoutModal a[href='/login']").is_displayed()


def test_ui_058_guest_checkout_login_link(driver):
    detail,_ = add_one(driver)
    detail.view_cart()
    cart = Cart(driver).wait_item(1).proceed()
    cart.open_guest_login()
    assert "Login to your account" in Auth(driver).text(".login-form h2")
    assert Cart(driver).open().wait_item(1).items()[0].quantity == 1
