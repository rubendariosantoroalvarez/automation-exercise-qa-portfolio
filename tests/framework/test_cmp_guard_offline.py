"""Local tests of consent boundary and rendered-name wait; not UI site tests."""
import pytest
from pages.consent import CMP_CONTROLS, ConsentBlocked, require_clear_consent
from pages.home import Home

pytestmark=pytest.mark.offline


class Node:
    def __init__(self,shown,text=""):
        self.shown=shown
        self.text=text
    def is_displayed(self): return self.shown
    def click(self): raise AssertionError("A consent control must never be clicked")


class Driver:
    current_url="https://automationexercise.com/"
    def __init__(self,controls=None,names=None):
        self.controls=controls or {}
        self.names=list(names or [])
        self.name_reads=0
    def find_elements(self,by,selector):
        if selector==".features_items .productinfo p":
            self.name_reads+=1
            return self.names.pop(0) if len(self.names)>1 else self.names[0] if self.names else []
        return self.controls.get(selector,[])


@pytest.mark.parametrize("selector",CMP_CONTROLS)
def test_detects_each_observed_visible_consent_control(selector):
    driver=Driver({selector:[Node(True)]})
    with pytest.raises(ConsentBlocked,match="no consent action"):
        require_clear_consent(driver)
    assert driver.qa_consent_blocked


def test_hidden_consent_templates_are_not_treated_as_decisions():
    driver=Driver({CMP_CONTROLS[0]:[Node(False)]})
    require_clear_consent(driver)
    assert not getattr(driver,"qa_consent_blocked",False)


def test_latched_block_stops_following_actions_even_if_prompt_disappears():
    driver=Driver({CMP_CONTROLS[1]:[Node(True)]})
    with pytest.raises(ConsentBlocked): require_clear_consent(driver)
    driver.controls={}
    with pytest.raises(ConsentBlocked): require_clear_consent(driver)


def test_featured_wait_excludes_invisible_text_and_waits_for_rendered_name():
    driver=Driver(names=[[Node(False,"not rendered"),Node(True," ")],[Node(True," Visible example ")]])
    assert Home(driver).featured_names()==["Visible example"]
    assert driver.name_reads==2


def test_featured_wait_checks_consent_before_any_name_assertion():
    driver=Driver({CMP_CONTROLS[0]:[Node(True)]},[[Node(True,"Visible example")]])
    with pytest.raises(ConsentBlocked):
        Home(driver).featured_names()
    assert driver.name_reads==0
