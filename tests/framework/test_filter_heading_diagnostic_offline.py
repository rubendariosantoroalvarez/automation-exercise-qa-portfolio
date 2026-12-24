"""Preserve original heading membership, bounded public route/name diagnostics."""
import json
import pytest
from pages.catalog import heading_diagnostic,enforce_heading_membership

pytestmark=pytest.mark.offline


def test_original_casefold_membership_silent_on_match(capsys):
    enforce_heading_membership("Women - Saree","WOMEN - Saree PRODUCTS","/category_products/7","/category_products/7")
    assert not capsys.readouterr().out


def test_interposed_text_failure_not_relaxed(capsys):
    with pytest.raises(AssertionError,match="not contained"):
        enforce_heading_membership("Women - Saree","Women - ad Saree PRODUCTS","/category_products/7","/category_products/7")
    d=json.loads(capsys.readouterr().out)
    assert d["path_equal"] is True and d["heading_contains_expected"] is False
    assert d["observed_heading"]=="Women - ad Saree PRODUCTS"


def test_encoded_brand_route_public_display():
    d=heading_diagnostic("Mast & Harbour","Brand - Other", "/brand_products/Mast & Harbour","/brand_products/Mast%20%26%20Harbour")
    assert d["path_equal"] is True and d["observed_path"]=="/brand_products/Mast & Harbour"


def test_unknown_route_redacted():
    d=heading_diagnostic("Polo","Other","/brand_products/Polo","/unrelated/private?secret=x")
    assert d["observed_path"]=="<unverified-filter-path>" and not d["path_equal"]


def test_bounded_title_and_no_url_or_email():
    d=heading_diagnostic("Women","name@example.invalid https://example.invalid/x "+"a"*180,"/category_products/1","/category_products/1")
    assert len(d["observed_heading"])<=120 and "example.invalid" not in d["observed_heading"]


def test_heading_mismatch_retains_full_spacing_not_normalized(capsys):
    with pytest.raises(AssertionError):
        enforce_heading_membership("Men - Jeans","Men  - Jeans PRODUCTS","/category_products/6","/category_products/6")
    assert json.loads(capsys.readouterr().out)["observed_heading"]=="Men  - Jeans PRODUCTS"
