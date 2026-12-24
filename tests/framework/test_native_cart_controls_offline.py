"""Exact shared guest/owner non-submit native removal contract, no browser."""
from types import SimpleNamespace
import pytest
from support.native_cart_controls import remove_evidence_valid,read_remove_evidence
pytestmark=pytest.mark.offline

def valid(**changes):
    return dict(unique_candidate=True,same_element=True,exact_row_in_table=True,
                anchor=True,no_form_submit=True,visible_enabled=True,product="2",
                href=None,target="",base_target="")|changes

@pytest.mark.parametrize("changes",[dict(unique_candidate=False),dict(same_element=False),dict(exact_row_in_table=False),
                                    dict(anchor=False),dict(no_form_submit=False),dict(visible_enabled=False),
                                    dict(product="1"),dict(href="/payment"),dict(target="_blank"),dict(base_target="_blank")])
def test_shared_native_removal_rejects_mismatch(changes):
    assert remove_evidence_valid(valid(),2)
    assert not remove_evidence_valid(valid(**changes),2)

def test_native_displayed_enabled_checked_independently():
    page=SimpleNamespace(driver=SimpleNamespace(execute_script=lambda *_:valid()))
    element=SimpleNamespace(is_displayed=lambda:False,is_enabled=lambda:True)
    assert not remove_evidence_valid(read_remove_evidence(page,element,2),2)
