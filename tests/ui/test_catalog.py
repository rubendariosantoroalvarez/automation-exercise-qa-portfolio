import pytest
from urllib.parse import urlparse
from pages.catalog import Catalog, Detail, enforce_exact_product_match

pytestmark = [pytest.mark.live, pytest.mark.ui]


def test_ui_016_catalog_contains_valid_cards(driver):
    listings = Catalog(driver).open().listings()
    assert len(listings) > 1
    assert all(x.name and x.price > 0 for x in listings)


def test_ui_017_product_links_are_unique(driver):
    listings = Catalog(driver).open().listings()
    assert len({x.path for x in listings}) == len(listings)
    assert all(x.path.startswith("/product_details/") for x in listings)


@pytest.mark.parametrize("index", [
    pytest.param(0,id="UI-018-first-product"),
    pytest.param(1,id="UI-019-second-product"),
    pytest.param(2,id="UI-020-third-product"),
    pytest.param(3,id="UI-021-fourth-product"),
])
def test_detail_matches_listing_and_required_attributes(driver,index):
    catalog = Catalog(driver).open()
    listing = catalog.listings()[index]
    if index==0:
        # Keep previously approved UI-018 behavior unchanged.
        catalog.detail(listing)
        detail = Detail(driver).details()
        assert (detail["name"],detail["price"]) == (listing.name,listing.price)
    else:
        catalog.verified_detail(listing)
        detail_page=Detail(driver)
        observed=detail_page.observed_identity()
        enforce_exact_product_match(listing,observed,urlparse(driver.current_url).path,"visible-detail")
        detail={"attributes":detail_page.text(".product-information")}
    assert all(label in detail["attributes"] for label in ("Category:", "Availability:", "Condition:", "Brand:"))


def test_ui_022_default_quantity(driver):
    detail = Detail(driver).open(1)
    assert detail.visible("#quantity").get_attribute("value") == "1"
    assert detail.visible("#quantity").get_attribute("type") == "number"


def test_ui_023_review_form_surface(driver):
    detail = Detail(driver).open(1)
    assert "WRITE YOUR REVIEW" in detail.text(".category-tab").upper()
    assert all(detail.visible(sel).is_displayed() for sel in ("#name","#email","#review","#button-review"))
    # Read-only: do not submit a review.
