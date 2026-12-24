from dataclasses import dataclass
from urllib.parse import urlparse, unquote
import re
import json

from pages.base import Page
from support.settings import pace
from selenium.common.exceptions import WebDriverException, StaleElementReferenceException
from selenium.webdriver.support import expected_conditions as EC


@dataclass(frozen=True)
class Listing:
    path: str
    name: str
    price: int


def price_value(text):
    return int(re.sub(r"[^0-9]", "", text))


def verified_detail_href(href, expected_path):
    """Only exact public product path on the allowed practice origin."""
    try:
        url=urlparse(href)
        return bool(re.fullmatch(r"/product_details/[1-9][0-9]*",expected_path)
                    and url.scheme=="https" and url.hostname=="automationexercise.com"
                    and url.port in {None,443} and not url.username and not url.password
                    and url.path==expected_path and not url.query and not url.fragment)
    except (ValueError,TypeError):
        return False


def _safe_public_name(name):
    """Bounded diagnostic only; never alter actual equality or capture page text."""
    value=str(name)
    value=re.sub(r"https?://\S+|[^\s@]+@[^\s@]+", "<redacted>", value, flags=re.I)
    value=re.sub(r"[A-Za-z0-9_-]{20,}", "<redacted>",value)
    return "".join(c if c.isprintable() or c in " \t\n\r" else "?" for c in value)[:120]


def _safe_product_path(path):
    return path if isinstance(path,str) and re.fullmatch(r"/product_details/[1-9][0-9]*",path) else "<unverified-product-path>"


def comparison_diagnostic(listing, detail, actual_path, stage):
    """Bound only the selected product's public name, numeric price and path."""
    return {"stage":stage,"expected_path":_safe_product_path(listing.path),
            "observed_path":_safe_product_path(actual_path),
            "expected_name":_safe_public_name(listing.name),
            "observed_name":_safe_public_name(detail["name"]),
            "expected_price":listing.price,"observed_price":detail["price"],
            "name_equal":listing.name==detail["name"],
            "price_equal":listing.price==detail["price"],
            "path_equal":listing.path==actual_path}


def enforce_exact_product_match(listing,detail,actual_path,stage):
    if (listing.name,listing.price,listing.path)!=(detail["name"],detail["price"],actual_path):
        print(json.dumps(comparison_diagnostic(listing,detail,actual_path,stage),ensure_ascii=True))
        raise AssertionError("Selected public product name/price/path mismatch; see bounded diagnostic")


def search_result_diagnostic(expected, listings, limit=8):
    """Bounded public product labels and paths, separately from exact assertion."""
    names=[entry.name.casefold() for entry in listings]
    matches=names.count(expected.casefold()) if expected is not None else 0
    return {"criterion":"exact_casefold_name_membership" if expected is not None else "empty_results",
            "expected_name":_safe_public_name(expected) if expected is not None else None,
            "result_count":len(listings),"exact_matches":matches,
            "observed":[{"path":_safe_product_path(entry.path),"name":_safe_public_name(entry.name)}
                        for entry in listings[:max(0,min(limit,8))]]}


def enforce_search_exact(expected,listings):
    """Same original exact casefold membership; never use substring as a pass."""
    if expected.casefold() not in [entry.name.casefold() for entry in listings]:
        print(json.dumps(search_result_diagnostic(expected,listings),ensure_ascii=True))
        raise AssertionError("Expected public product label absent by exact membership; see bounded diagnostic")


def enforce_search_empty(listings):
    if listings:
        print(json.dumps(search_result_diagnostic(None,listings),ensure_ascii=True))
        raise AssertionError("Unexpected nonempty product search result; see bounded diagnostic")


def _safe_filter_path(path):
    if not isinstance(path,str):
        return "<unverified-filter-path>"
    path=unquote(path)
    if re.fullmatch(r"/category_products/[1-9][0-9]*",path) or re.fullmatch(r"/brand_products/[A-Za-z0-9 &'-]{1,60}",path):
        return path
    return "<unverified-filter-path>"


def heading_diagnostic(expected,actual,expected_path,actual_path):
    return {"criterion":"original_casefold_heading_membership",
            "expected_heading":_safe_public_name(expected),
            "observed_heading":_safe_public_name(actual),
            "expected_path":_safe_filter_path(expected_path),
            "observed_path":_safe_filter_path(actual_path),
            "heading_contains_expected":expected.casefold() in actual.casefold(),
            "path_equal":unquote(expected_path)==unquote(actual_path)}


def enforce_heading_membership(expected,actual,expected_path,actual_path):
    # Keep original heading membership exactly; route itself was already waited by POM.
    if expected.casefold() not in actual.casefold():
        print(json.dumps(heading_diagnostic(expected,actual,expected_path,actual_path),ensure_ascii=True))
        raise AssertionError("Expected visible filter heading not contained; see bounded diagnostic")


def _category_semantic_heading(text):
    """Only Unicode whitespace runs and case; never remove a token or suffix."""
    return " ".join(text.split()).casefold()


def enforce_category_heading_semantics(expected_category,actual,expected_path,actual_path):
    """Full category heading + Products, exact category route; no substring acceptance."""
    expected_full=expected_category+" Products"
    route_valid=(re.fullmatch(r"/category_products/[1-9][0-9]*",expected_path) is not None
                 and actual_path==expected_path)
    heading_equal=_category_semantic_heading(expected_full)==_category_semantic_heading(actual)
    if not (route_valid and heading_equal):
        print(json.dumps({"criterion":"full_category_heading_unicode_whitespace_casefold_and_exact_route",
                          "expected_heading":_safe_public_name(expected_full),
                          "observed_heading":_safe_public_name(actual),
                          "expected_path":_safe_filter_path(expected_path),
                          "observed_path":_safe_filter_path(actual_path),
                          "canonical_heading_equal":heading_equal,"path_equal":route_valid},ensure_ascii=True))
        raise AssertionError("Full semantic category heading or exact route mismatch; see diagnostic")


class Catalog(Page):
    CARDS = ".features_items .product-image-wrapper"

    def open(self):
        return self.visit("/products")

    def listings(self, *, allow_empty=False):
        self.require_clear_consent()
        if not allow_empty:
            self.visible(self.CARDS)
        result = []
        for card in self.driver.find_elements(*self.css(self.CARDS)):
            link = card.find_element(*self.css(".choose a")).get_attribute("href")
            name = card.find_element(*self.css(".productinfo p")).text.strip()
            price = price_value(card.find_element(*self.css(".productinfo h2")).text)
            result.append(Listing(urlparse(link).path, name, price))
        return result

    def search(self, query):
        self.fill("#search_product", query).click("#submit_search")
        self.wait_text(".features_items .title", "SEARCHED PRODUCTS")
        return self

    def category(self, group, id_):
        self.click(f"a[href='#{group}']")
        self.click(f"#{group} a[href='/category_products/{id_}']")
        return self.wait_path("/category_products/" + str(id_))

    def brand(self, name):
        self.click(f".brands-name a[href='/brand_products/{name}']")
        return self.wait_path("/brand_products/" + name)

    def detail(self, listing):
        return self.click(f".choose a[href='{listing.path}']").wait_path(listing.path)

    def verified_detail(self, listing):
        """For focused detail comparison: link and visible product values must share one card."""
        self.require_clear_consent()
        matches=[]
        for card in self.driver.find_elements(*self.css(self.CARDS)):
            for link in card.find_elements(*self.css(".choose a")):
                href=link.get_attribute("href")
                if verified_detail_href(href,listing.path):
                    matches.append((card,link))
        if len(matches)!=1:
            print(json.dumps({"stage":"card-link","expected_path":_safe_product_path(listing.path),"matches":len(matches)}))
            raise AssertionError("Selected public product not uniquely associated with one card/link")
        card,link=matches[0]
        self.require_clear_consent()
        name=card.find_element(*self.css(".productinfo p"))
        price=card.find_element(*self.css(".productinfo h2"))
        if not (card.is_displayed() and name.is_displayed() and price.is_displayed()
                and link.is_displayed() and link.is_enabled()):
            raise AssertionError("Selected public product card/link not visible and enabled")
        if not name.text.strip() or not re.search(r"[0-9]",price.text):
            raise AssertionError("Selected card lacks visible name or numeric price")
        enforce_exact_product_match(listing,{"name":name.text.strip(),"price":price_value(price.text)},listing.path,"card-recheck")
        pace()
        self.require_clear_consent()
        if not verified_detail_href(link.get_attribute("href"),listing.path) or not link.is_displayed() or not link.is_enabled():
            raise AssertionError("Selected link changed before click")
        try:
            link.click()
        except WebDriverException:
            self.driver.qa_navigation_halted=True
            raise
        return self.wait_path(listing.path)


class Detail(Page):
    def open(self, id_):
        return self.visit(f"/product_details/{id_}")

    def details(self):
        self.visible(".product-information")
        return {"name": self.text(".product-information h2"),
                "price": price_value(self.text(".product-information span span")),
                "attributes": self.text(".product-information")}

    def observed_identity(self):
        """Wait for actual displayed title and numeric price; do not strip inline markup."""
        self.visible(".product-information")
        def visible_values(driver):
            try:
                names=driver.find_elements(*self.css(".product-information h2"))
                prices=driver.find_elements(*self.css(".product-information span span"))
                visible_names=[n.text.strip() for n in names if n.is_displayed() and n.text.strip()]
                visible_prices=[p.text.strip() for p in prices if p.is_displayed() and re.search(r"[0-9]",p.text)]
                if len(visible_names)==len(visible_prices)==1:
                    return {"name":visible_names[0],"price":price_value(visible_prices[0])}
            except StaleElementReferenceException:
                return False
            return False
        return self.wait.until(self.guarded(visible_values))

    def quantity(self, number):
        self.fill("#quantity", str(number))
        return self

    def add(self):
        self.click(".product-information .cart")
        self.wait.until(self.guarded(EC.visibility_of_element_located(self.css("#cartModal"))))
        return self

    def view_cart(self):
        self.click("#cartModal a[href='/view_cart']")
        self.wait_path("/view_cart")
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        if guest is not None:
            guest._anonymous(self)
            guest.confirm_modal_transition("view_cart",self.driver.current_url)
        owner=getattr(self.driver,"qa_owned_ui_session",None)
        if owner is not None:owner.confirm_owned_view_cart(self)
        return self

    def continue_shopping(self):
        guest=getattr(self.driver,"qa_guest_cart_session",None)
        before=urlparse(self.driver.current_url)
        try:
            if guest is not None:guest.verify_modal_product_route(self.driver.current_url)
            self.click("#cartModal button.close-modal")
            self.wait.until(self.guarded(EC.invisibility_of_element_located(self.css("#cartModal"))))
            self.require_clear_consent()
            if guest is not None:
                after=urlparse(self.driver.current_url)
                if (before.path,before.query,before.fragment)!=(after.path,after.query,after.fragment) or before.query or before.fragment:
                    guest.stop("modal close did not retain exact product route")
                guest._anonymous(self)
                modals=self.driver.find_elements(*self.css("#cartModal"))
                if len(modals)!=1 or modals[0].is_displayed():
                    guest.stop("modal dismissal not positively confirmed")
                guest.confirm_modal_transition("close",self.driver.current_url)
                print("QA_GUEST_CART_MODAL: normal close returned; same product route and single hidden modal confirmed")
        except WebDriverException:
            if guest is not None:
                guest.blocked=True
                self.driver.qa_navigation_halted=True
            raise
        return self
