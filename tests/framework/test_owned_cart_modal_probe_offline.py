"""Use local doubles only. No account, order or questionable modal click."""
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from scripts.probe_owned_cart_modal_ui051 import ModalDiagnosticGuest,exact_owned_line,main
from support.guest_cart import GuestCartBlocked
from support.stateful_global import GlobalStatefulHold
pytestmark=pytest.mark.offline

def make():return ModalDiagnosticGuest(51,{1},1,{1},False,prepared=True)
def row(id_=1,qty=1):return SimpleNamespace(id_=id_,quantity=qty)

def test_exact_case_one_add_and_owned_line():
    s=make();s.register_add("https://automationexercise.com/product_details/1",1);s.armed_id=None
    assert exact_owned_line([row()]).id_==1
    with pytest.raises(GuestCartBlocked):s.register_add("https://automationexercise.com/product_details/1",1)

@pytest.mark.parametrize("rows",[[],[row(2)],[row(qty=2)],[row(),row()]])
def test_unexpected_line_holds(rows):
    with pytest.raises(ValueError):exact_owned_line(rows)

@pytest.mark.parametrize("selector",["#cartModal button.close-modal",".check_out","a[href='/payment']","[data-qa='signup-button']"])
def test_modal_diagnostic_never_clicks_disputed_close_or_effectful_other_control(selector):
    with pytest.raises(GuestCartBlocked):make().guard_click(selector)

def test_global_veto_prevents_driver():
    with patch("scripts.probe_owned_cart_modal_ui051.require_global_stateful_clearance",side_effect=GlobalStatefulHold("prior pending")):
        with patch("scripts.probe_owned_cart_modal_ui051.webdriver.Chrome") as chrome:
            with pytest.raises(SystemExit,match="prior pending"):main(["--live","--allow-qa-consent","--confirm-prior-stateful-recovery"])
            chrome.assert_not_called()
