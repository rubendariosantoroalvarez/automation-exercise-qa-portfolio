"""Case-binding checks only, reuse already verified V20 recovery method."""
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from scripts.recover_guest_cart_ui057 import EXPECTED_CASE,EXPECTED_PRODUCT,EXPECTED_QUANTITY,verified_owned_rows,RecoveryHold,main
pytestmark=pytest.mark.offline

def test_exact_case_binding_and_owned_row():
    assert (EXPECTED_CASE,EXPECTED_PRODUCT,EXPECTED_QUANTITY)==(57,1,1)
    assert verified_owned_rows([SimpleNamespace(id_=1,quantity=1)])==(1,)
    assert verified_owned_rows([])==()
    with pytest.raises(RecoveryHold):verified_owned_rows([SimpleNamespace(id_=1,quantity=2)])

def test_prior_case051_not_admitted():
    with patch("scripts.recover_guest_cart_ui057.webdriver.Chrome") as chrome:
        with pytest.raises(SystemExit):main(["--case","UI051","--profile-directory","not-existing","--live-recovery","--confirm-prior-normal-quit-and-exclusive-profile"])
        chrome.assert_not_called()

def test_missing_global_recovery_opt_in_no_browser():
    with patch("scripts.recover_guest_cart_ui057.webdriver.Chrome") as chrome:
        with pytest.raises(SystemExit):main(["--case","UI057","--profile-directory","not-existing"])
        chrome.assert_not_called()

def test_invitation_recovery_metadata_is_readonly_no_raw_values():
    from scripts.recover_guest_cart_ui057 import INVITATION_METADATA_SCRIPT
    for forbidden in (".click(",".value","innerHTML","outerHTML","localStorage","cookie"):
        assert forbidden not in INVITATION_METADATA_SCRIPT
    assert "href_category" in INVITATION_METADATA_SCRIPT and "associated_do_action" in INVITATION_METADATA_SCRIPT
