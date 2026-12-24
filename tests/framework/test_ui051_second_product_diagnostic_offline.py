"""Separate UI051 diagnostic policy and public comparison; no browser action."""
from unittest.mock import patch
import pytest
from scripts.probe_ui051_second_product import comparison,safe_numeric,SecondProductDiagnosticGuest,main
from support.guest_cart import GuestCartBlocked
from support.stateful_global import GlobalStatefulHold
pytestmark=pytest.mark.offline

def make():return SecondProductDiagnosticGuest(51,{1,2},2,{1,2},False,prepared=True)

def test_second_product_exact_fields_and_independent_flags():
    d=comparison({"name":"Men  Tshirt","price":400},{"name":"Men  TshirtMen's T-Shirts","price":400,"quantity":2,"total":800},expected_id=2,expected_qty=2,route="/view_cart")
    assert d["name_equal"] is False
    assert d["unit_price_equal"] and d["quantity_equal"] and d["total_equal"]
    assert d["observed_total_matches_observed_unit_times_qty"]

def test_total_discrepancy_separate_from_name():
    d=comparison({"name":"Men Tshirt","price":400},{"name":"Men Tshirt","price":400,"quantity":2,"total":799},expected_id=2,expected_qty=2,route="/view_cart")
    assert d["name_equal"] and d["unit_price_equal"] and d["quantity_equal"]
    assert not d["total_equal"] and not d["observed_total_matches_observed_unit_times_qty"]

def test_unknown_actual_unit_not_inferred_from_total_or_expected():
    d=comparison({"name":"Men Tshirt","price":400},{"name":"Men Tshirt","price":None,"quantity":2,"total":800},expected_id=2,expected_qty=2,route="/view_cart")
    assert d["observed_unit_price"] is None and d["unit_price_equal"] is None
    assert d["observed_total_matches_observed_unit_times_qty"] is None and d["total_equal"] is True
    assert safe_numeric(None) is None and safe_numeric("") is None

def test_public_names_are_bounded_and_comparison_not_normalized():
    text="Men  Tshirt"+"a"*40+" user@example.invalid"
    d=comparison({"name":"Men Tshirt","price":400},{"name":text,"price":400,"quantity":2,"total":800},expected_id=2,expected_qty=2,route="/view_cart")
    assert d["name_equal"] is False and "user@example.invalid" not in d["observed_name"] and len(d["observed_name"])<=120

def test_diagnostic_only_original_two_adds_and_positive_modal_transition():
    s=make();s.register_add("https://automationexercise.com/product_details/1",1);s.armed_id=None
    s.confirm_modal_transition("close","https://automationexercise.com/product_details/1")
    s.register_add("https://automationexercise.com/product_details/2",2);s.armed_id=None
    assert s.attempted_quantities=={1:1,2:2}
    with pytest.raises(GuestCartBlocked):s.register_add("https://automationexercise.com/product_details/2",2)

@pytest.mark.parametrize("click",[".check_out","a[href='/payment']","[data-qa='login-button']"])
def test_diagnostic_forbids_checkout_payment_auth(click):
    with pytest.raises(GuestCartBlocked):make().guard_click(click)

def test_global_veto_prevents_driver():
    with patch("scripts.probe_ui051_second_product.require_global_stateful_clearance",side_effect=GlobalStatefulHold("prior pending")):
        with patch("scripts.probe_ui051_second_product.webdriver.Chrome") as chrome:
            with pytest.raises(SystemExit,match="prior pending"):main(["--live","--allow-qa-consent","--confirm-prior-stateful-recovery"])
            chrome.assert_not_called()

def test_visible_price_text_separate_from_original_numeric_parser():
    d=comparison({"name":"Men Tshirt","price":400,"price_text":"Rs. 400"},
                 {"name":"Men Tshirt","price":400,"price_text":"Rs. 400","quantity":2,"quantity_text":"2","total":800,"total_text":"Rs. 800"},
                 expected_id=2,expected_qty=2,route="/view_cart")
    assert d["expected_unit_price_text"]=="Rs. 400" and d["observed_unit_price_text"]=="Rs. 400"
    assert d["observed_total_text"]=="Rs. 800" and d["observed_quantity_text"]=="2"
