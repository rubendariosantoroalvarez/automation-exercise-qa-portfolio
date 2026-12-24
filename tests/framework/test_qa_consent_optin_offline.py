"""New opt-in consent policy against test doubles; no network or real browser."""
from pathlib import Path
import pytest
from selenium.common.exceptions import TimeoutException, WebDriverException, StaleElementReferenceException
from pages import consent

pytestmark=pytest.mark.offline


class Node:
    tag_name="button"
    def __init__(self,label="",shown=True,enabled=True,on_click=None):
        self.label,self.shown,self.enabled=label,shown,enabled
        self.on_click=on_click
        self.clicks=0
    def is_displayed(self): return self.shown
    def is_enabled(self): return self.enabled
    def get_dom_attribute(self,name):
        assert name=="aria-label"
        return self.label
    def click(self):
        self.clicks+=1
        if self.on_click: self.on_click()


class FakeDriver:
    current_url="https://automationexercise.com/"
    def __init__(self,profile):
        self.capabilities={"chrome":{"userDataDir":str(profile)}}
        self.qa_consent_approval=consent.QAConsentApproval(profile)
        self.accept=Node("Consentir",on_click=lambda:self.controls.clear())
        self.manage=Node("Gestionar opciones")
        self.controls={consent.CMP_ROOT:[Node()],consent.CMP_CONTROLS[0]:[self.accept],
                       consent.CMP_CONTROLS[1]:[self.manage],consent.EXACT_CONSENT:[self.accept],
                       consent.EXACT_MANAGE:[self.manage]}
    def find_elements(self,by,selector): return self.controls.get(selector,[])


@pytest.fixture
def ready(tmp_path,monkeypatch):
    profile=tmp_path/"ae-qa-consent-example"
    profile.mkdir()
    monkeypatch.setattr(consent,"pace",lambda:None)
    return FakeDriver(profile)


def test_one_exact_visible_click_and_verify_then_no_additional_click(ready,capsys):
    consent.require_clear_consent(ready)
    assert ready.accept.clicks==1 and ready.manage.clicks==0
    assert ready.qa_consent_approval.attempted and ready.qa_consent_approval.verified
    consent.require_clear_consent(ready)
    assert ready.accept.clicks==1
    assert "single explicit temporary-profile decision" in capsys.readouterr().out


def test_absent_prompt_never_clicks(ready):
    ready.controls={}
    consent.require_clear_consent(ready)
    assert ready.accept.clicks==0 and not ready.qa_consent_approval.attempted


@pytest.mark.parametrize("reason",["default-off","wrong-profile","external-origin","wrong-port","other-path","userinfo","wrong-label","ambiguous","preferences-visible","unknown-root","disabled"])
def test_unverified_decision_blocks_without_click(ready,reason,tmp_path):
    if reason=="default-off": del ready.qa_consent_approval
    elif reason=="wrong-profile":
        alternate=tmp_path/"ae-qa-consent-other";alternate.mkdir()
        ready.capabilities["chrome"]["userDataDir"]=str(alternate)
    elif reason=="external-origin": ready.current_url="https://example.invalid/"
    elif reason=="wrong-port": ready.current_url="https://automationexercise.com:444/"
    elif reason=="other-path": ready.current_url="https://automationexercise.com/products"
    elif reason=="userinfo": ready.current_url="https://x@automationexercise.com/"
    elif reason=="wrong-label": ready.accept.label="Aceptar todo"
    elif reason=="ambiguous": ready.controls[consent.EXACT_CONSENT].append(Node("Consentir"))
    elif reason=="preferences-visible": ready.controls[consent.CMP_CONTROLS[3]]=[Node("Confirmar opciones")]
    elif reason=="unknown-root": ready.controls={consent.CMP_ROOT:[Node()]}
    else: ready.accept.enabled=False
    with pytest.raises(consent.ConsentBlocked): consent.require_clear_consent(ready)
    assert ready.accept.clicks==ready.manage.clicks==0 and ready.qa_consent_blocked


def test_reappearance_is_blocked_without_retry(ready):
    saved=dict(ready.controls)
    consent.require_clear_consent(ready)
    ready.controls=saved
    with pytest.raises(consent.ConsentBlocked): consent.require_clear_consent(ready)
    assert ready.accept.clicks==1 and ready.qa_consent_blocked


def test_uncertain_click_never_retried(ready):
    def fail(): raise WebDriverException("test double")
    ready.accept.on_click=fail
    with pytest.raises(consent.ConsentBlocked,match="uncertain"):consent.require_clear_consent(ready)
    assert ready.accept.clicks==1 and ready.qa_consent_approval.attempted
    with pytest.raises(consent.ConsentBlocked): consent.require_clear_consent(ready)
    assert ready.accept.clicks==1


def test_timeout_after_click_blocks_without_retry(ready,monkeypatch):
    class NoClear:
        def __init__(self,*args):pass
        def until(self,_):raise TimeoutException("test double")
    ready.accept.on_click=lambda:None
    monkeypatch.setattr(consent,"WebDriverWait",NoClear)
    with pytest.raises(consent.ConsentBlocked,match="uncertain"): consent.require_clear_consent(ready)
    assert ready.accept.clicks==1 and not ready.qa_consent_approval.verified


def test_prompt_changes_before_click(ready,monkeypatch):
    monkeypatch.setattr(consent,"pace",lambda:setattr(ready.accept,"label","Otro"))
    with pytest.raises(consent.ConsentBlocked,match="changed"):consent.require_clear_consent(ready)
    assert ready.accept.clicks==0


def test_stale_prompt_blocks(ready):
    def stale():raise StaleElementReferenceException("test double")
    ready.accept.is_displayed=stale
    with pytest.raises(consent.ConsentBlocked):consent.require_clear_consent(ready)
    assert ready.accept.clicks==0
