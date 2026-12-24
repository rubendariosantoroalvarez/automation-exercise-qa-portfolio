"""Category-only semantic heading oracle; no site calls or product label changes."""
import json
import pytest
from pages.catalog import enforce_category_heading_semantics

pytestmark=pytest.mark.offline


@pytest.mark.parametrize("actual",["Men - Tshirts Products","MEN -  Tshirts PRODUCTS","Men\u00a0-\tTshirts\nProducts"])
def test_full_heading_accepts_only_whitespace_case_equivalence(actual,capsys):
    enforce_category_heading_semantics("Men - Tshirts",actual,"/category_products/3","/category_products/3")
    assert not capsys.readouterr().out


@pytest.mark.parametrize("actual",["Men - Tshirts Ad PRODUCTS","Men - Tshirts PRODUCTS sale","Men - Jeans Products","Men - Tshirts"])
def test_extra_or_wrong_or_missing_tokens_not_swallowed(actual,capsys):
    with pytest.raises(AssertionError):
        enforce_category_heading_semantics("Men - Tshirts",actual,"/category_products/3","/category_products/3")
    assert json.loads(capsys.readouterr().out)["canonical_heading_equal"] is False


def test_wrong_category_route_fails_even_with_heading_match(capsys):
    with pytest.raises(AssertionError):
        enforce_category_heading_semantics("Men - Tshirts","Men - Tshirts Products","/category_products/3","/category_products/6")
    assert json.loads(capsys.readouterr().out)["path_equal"] is False


def test_kids_full_public_category_name_required(capsys):
    enforce_category_heading_semantics("Kids - Tops & Shirts","KIDS - TOPS & SHIRTS PRODUCTS","/category_products/5","/category_products/5")
    with pytest.raises(AssertionError):
        enforce_category_heading_semantics("Kids - Tops & Shirts","Kids - Tops Products","/category_products/5","/category_products/5")
    assert json.loads(capsys.readouterr().out)["canonical_heading_equal"] is False


def test_women_saree_full_semantic_name_path_and_no_ad_suffix(capsys):
    enforce_category_heading_semantics("Women - Saree","Women -  Saree PRODUCTS","/category_products/7","/category_products/7")
    with pytest.raises(AssertionError):
        enforce_category_heading_semantics("Women - Saree","Women - Saree Women's Clothing PRODUCTS","/category_products/7","/category_products/7")
    assert json.loads(capsys.readouterr().out)["canonical_heading_equal"] is False
