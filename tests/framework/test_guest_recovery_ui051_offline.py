"""No browser/network: exact retained-case authorization and recovery plan."""
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from scripts.recover_guest_cart_ui051 import (
    RecoveryHold, RecoveryConsentBoundary, RecoveryGuest, checked_profile, verified_owned_rows, verify_native_recovery_remove, main,
)
from pages.consent import ConsentBlocked

pytestmark=pytest.mark.offline

def row(id_=1,qty=1):return SimpleNamespace(id_=id_,quantity=qty)

def test_only_empty_or_one_exact_owned_row():
    assert verified_owned_rows([])==()
    assert verified_owned_rows([row()])==(1,)

@pytest.mark.parametrize("rows",[[row(2)],[row(qty=2)],[row(),row()],[row(),row(9)]])
def test_unexpected_identity_or_quantity_holds(rows):
    with pytest.raises(RecoveryHold):verified_owned_rows(rows)

def test_retained_profile_metadata_exact_no_contents_read(tmp_path):
    p=tmp_path/"ae-qa-consent-retained";p.mkdir()
    assert checked_profile(p,temp_root=tmp_path)==p
    wrong=tmp_path/"user-profile";wrong.mkdir()
    with pytest.raises(RecoveryHold):checked_profile(wrong,temp_root=tmp_path)
    outside=tmp_path/"other";outside.mkdir();nested=outside/"ae-qa-consent-retained";nested.mkdir()
    with pytest.raises(RecoveryHold):checked_profile(nested,temp_root=tmp_path)

def test_reappearing_cmp_never_acted_on(tmp_path):
    b=RecoveryConsentBoundary(tmp_path)
    driver=SimpleNamespace()
    with pytest.raises(ConsentBlocked):b.act_once(driver)
    assert driver.qa_consent_blocked

@pytest.mark.parametrize("flags",[[],["--live-recovery"],["--confirm-prior-normal-quit-and-exclusive-profile"]])
def test_gate_requires_exact_external_prior_quit_and_live_opt_in(flags):
    with patch("scripts.recover_guest_cart_ui051.webdriver.Chrome") as chrome:
        with pytest.raises(SystemExit):main(["--case","UI051","--profile-directory","not-a-profile",*flags])
        chrome.assert_not_called()


@pytest.mark.parametrize("route",["/","/login","/checkout","/product_details/1"])
def test_recovery_route_fence_only_cart(route):
    from support.guest_cart import GuestCartBlocked
    g=RecoveryGuest(51,{1},1,{1},False,prepared=True,attempted_ids={1},adds=1)
    g.guard_target("/view_cart")
    with pytest.raises(GuestCartBlocked):g.guard_target(route)


def test_recovery_cannot_add_or_checkout():
    from support.guest_cart import GuestCartBlocked
    g=RecoveryGuest(51,{1},1,{1},False,prepared=True,attempted_ids={1},adds=1)
    with pytest.raises(GuestCartBlocked):g.guard_click(".product-information .cart")


def valid_remove(**overrides):
    return dict(unique_candidate=True,same_element=True,exact_row_in_table=True,
                anchor=True,no_form_submit=True,visible_enabled=True,product="1",
                href=None,target="",base_target="")|overrides

def test_exact_unique_native_recovery_anchor():
    verify_native_recovery_remove(valid_remove())

@pytest.mark.parametrize("changes",[
    dict(unique_candidate=False),dict(same_element=False),dict(exact_row_in_table=False),
    dict(anchor=False),dict(no_form_submit=False),dict(visible_enabled=False),
    dict(product="2"),dict(href="/checkout"),dict(target="_blank"),dict(base_target="_blank")])
def test_native_recovery_remove_withheld_on_wrong_control(changes):
    with pytest.raises(RecoveryHold):verify_native_recovery_remove(valid_remove(**changes))
