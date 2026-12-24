from dataclasses import dataclass

from pages.base import Page
from pages.catalog import price_value
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


@dataclass(frozen=True)
class CartItem:
    id_: int
    name: str
    price: int
    quantity: int
    total: int


class Cart(Page):
    def open(self):
        return self.visit("/view_cart")

    def items(self):
        self.require_clear_consent()
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        state=guest or owner
        rows = self.driver.find_elements(*self.css("#cart_info_table tbody tr"))
        if state is None:
            rows=[row for row in rows if (row.get_attribute("id") or "").startswith("product-") and row.is_displayed()]
        else:
            import re
            if any(not re.fullmatch(r"product-[1-9][0-9]*",row.get_attribute("id") or "") or not row.is_displayed() for row in rows):
                state.stop("cart contains hidden or unrecognized DOM row")
        items=[CartItem(int(row.get_attribute("id").split("-")[-1]),
                         row.find_element(*self.css(".cart_description h4")).text.strip(),
                         price_value(row.find_element(*self.css(".cart_price")).text),
                         price_value(row.find_element(*self.css(".cart_quantity")).text),
                         price_value(row.find_element(*self.css(".cart_total_price")).text))
                for row in rows]
        if state is not None:state.validate_rows(items)
        return items

    def wait_item(self, id_):
        self.visible(f"#product-{id_}")
        return self

    def remove(self, id_):
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_cart_remove(id_)
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:guest.guard_remove(id_)
        self.click(f"#product-{id_} .cart_quantity_delete")
        self.wait.until(self.guarded(EC.invisibility_of_element_located(self.css(f"#product-{id_}"))))
        return self

    def proceed(self):
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.guard_cart_proceed(self.items())
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:guest.guard_proceed(self.items())
        try:
            self.click(".check_out")
        except TimeoutException:
            if owner is not None and not owner.own_checkout_attempted and not owner.blocked:
                owner.refuse_checkout_before_dispatch(self,self.items())
            raise
        if guest is not None or owner is not None:self.assert_origin()
        if guest is not None:
            self.visible("#checkoutModal")
            self.visible("#checkoutModal a[href='/login']")
            guest.confirm_invitation(self)
        return self

    def open_guest_login(self):
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is None:raise RuntimeError("Explicit guest invitation scope required")
        self.click("#checkoutModal a[href='/login']").wait_path("/login")
        self.visible("[data-qa='login-button']")
        self.visible("[data-qa='signup-button']")
        guest.confirm_login_surface(self)
        return self


class Checkout(Page):
    def payment_entry(self):
        """Observe the Place Order link but never trigger it."""
        return self.visible("a[href='/payment']")
