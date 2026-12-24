from uuid import uuid4
import pytest
from urllib.parse import urlparse
from pages.catalog import Catalog, enforce_search_exact, enforce_search_empty, enforce_heading_membership, enforce_category_heading_semantics

pytestmark = [pytest.mark.live, pytest.mark.ui]

@pytest.mark.parametrize("query,expected", [
    pytest.param("Blue Top", "Blue Top", id="UI-024-blue-top"),
    pytest.param("Men Tshirt", "Men Tshirt", id="UI-025-men-tshirt"),
    pytest.param("Sleeveless Dress", "Sleeveless Dress", id="UI-026-sleeveless-dress"),
    pytest.param("Winter Top", "Winter Top", id="UI-027-winter-top"),
    pytest.param("Summer White Top", "Summer White Top", id="UI-028-summer-white-top"),
    pytest.param("Fancy Green Top", "Fancy Green Top", id="UI-029-fancy-green-top"),
    pytest.param("blue top", "Blue Top", id="UI-030-case-insensitive"),
])
def test_search_known_product(driver,query,expected):
    catalog = Catalog(driver).open().search(query)
    enforce_search_exact(expected,catalog.listings())


def test_ui_031_search_nonexistent(driver):
    catalog = Catalog(driver).open().search("no-such-product-"+uuid4().hex)
    enforce_search_empty(catalog.listings(allow_empty=True))


@pytest.mark.parametrize("group,id_,heading", [
    pytest.param("Women",1,"Women - Dress",id="UI-032-women-dress"),
    pytest.param("Women",2,"Women - Tops",id="UI-033-women-tops"),
    pytest.param("Women",7,"Women - Saree",id="UI-034-women-saree"),
    pytest.param("Men",3,"Men - Tshirts",id="UI-035-men-tshirts"),
    pytest.param("Men",6,"Men - Jeans",id="UI-036-men-jeans"),
    pytest.param("Kids",4,"Kids - Dress",id="UI-037-kids-dress"),
    pytest.param("Kids",5,"Kids - Tops & Shirts",id="UI-038-kids-tops"),
])
def test_categories(driver,group,id_,heading):
    catalog = Catalog(driver).open().category(group,id_)
    actual=catalog.text(".features_items .title")
    if id_ in {3,4,5,6,7}:
        enforce_category_heading_semantics(heading,actual,f"/category_products/{id_}",urlparse(driver.current_url).path)
    else:
        # Preserve V9 originals for already approved Women category cases.
        enforce_heading_membership(heading,actual,f"/category_products/{id_}",urlparse(driver.current_url).path)
    assert catalog.listings()


@pytest.mark.parametrize("brand", [
    pytest.param("Polo",id="UI-039-polo"),
    pytest.param("H&M",id="UI-040-hm"),
    pytest.param("Madame",id="UI-041-madame"),
    pytest.param("Mast & Harbour",id="UI-042-mast-harbour"),
    pytest.param("Babyhug",id="UI-043-babyhug"),
    pytest.param("Allen Solly Junior",id="UI-044-allen-solly-junior"),
    pytest.param("Kookie Kids",id="UI-045-kookie-kids"),
    pytest.param("Biba",id="UI-046-biba"),
])
def test_brands(driver,brand):
    catalog = Catalog(driver).open().brand(brand)
    enforce_heading_membership(brand,catalog.text(".features_items .title"),f"/brand_products/{brand}",urlparse(driver.current_url).path)
    listings = catalog.listings()
    assert listings
    # Verify an item detail really belongs to the selected brand.
    catalog.detail(listings[0])
    from pages.catalog import Detail
    attributes = Detail(driver).details()["attributes"]
    lines = [line.partition(":")[2].strip() for line in attributes.splitlines() if line.startswith("Brand:")]
    assert lines and lines[0].casefold() == brand.casefold()
