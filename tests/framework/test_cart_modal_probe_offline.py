"""Guard checks for read-only modal discovery; no profile or browser launched."""
from unittest.mock import patch
import pytest
from scripts.probe_cart_modal_surface import main,PROBE_SCRIPT
pytestmark=pytest.mark.offline

@pytest.mark.parametrize("flags",[[],["--live","--allow-qa-consent"],["--confirm-prior-stateful-recovery"],["--live","--confirm-prior-stateful-recovery"]])
def test_probe_withheld_without_all_optins(flags):
    with patch("scripts.probe_cart_modal_surface.webdriver.Chrome") as chrome:
        with pytest.raises(SystemExit):main(flags)
        chrome.assert_not_called()

def test_probe_cannot_read_or_act_on_cart():
    assert ".click(" not in PROBE_SCRIPT and ".value" not in PROBE_SCRIPT and "innerHTML" not in PROBE_SCRIPT
    assert "data_dismiss" in PROBE_SCRIPT and "data_bs_dismiss" in PROBE_SCRIPT

def test_probe_withheld_when_global_metadata_not_clear():
    from support.stateful_global import GlobalStatefulHold
    with patch("scripts.probe_cart_modal_surface.require_global_stateful_clearance",side_effect=GlobalStatefulHold("prior pending")):
        with patch("scripts.probe_cart_modal_surface.webdriver.Chrome") as chrome:
            with pytest.raises(SystemExit,match="prior pending"):main(["--live","--allow-qa-consent","--confirm-prior-stateful-recovery"])
            chrome.assert_not_called()
