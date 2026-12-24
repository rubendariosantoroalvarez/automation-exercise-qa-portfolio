"""Read-only navigation profile admission and pacing: local doubles only."""
import pytest
from pages.consent import QAConsentApproval, ConsentBlocked
from pages.base import Page
from support import settings

pytestmark=pytest.mark.offline


class Driver:
    current_url="about:blank"
    def __init__(self,path,batch=True):
        self.capabilities={"chrome":{"userDataDir":str(path)}}
        self.qa_consent_approval=QAConsentApproval(path,batch=batch)


@pytest.fixture
def profile(tmp_path):
    p=tmp_path/"ae-qa-consent-example";p.mkdir();return p


def test_exactly_six_readonly_admissions_then_hold(profile):
    d=Driver(profile); approval=d.qa_consent_approval
    approval.admit_navigation(d)
    for path in ["/products","/view_cart","/login","/test_cases","/api_list"]:
        d.current_url="https://automationexercise.com"+path
        approval.admit_navigation(d)
    assert approval.admissions==6
    with pytest.raises(ConsentBlocked): approval.admit_navigation(d)
    assert d.qa_consent_blocked


def test_single_optin_still_permits_only_one_admission(profile):
    d=Driver(profile,batch=False);a=d.qa_consent_approval
    a.admit_navigation(d);d.current_url="https://automationexercise.com/"
    with pytest.raises(ConsentBlocked):a.admit_navigation(d)


def test_first_admission_requires_blank(profile):
    d=Driver(profile);d.current_url="https://automationexercise.com/"
    with pytest.raises(ConsentBlocked):d.qa_consent_approval.admit_navigation(d)


@pytest.mark.parametrize("target",["https://www.automationexercise.com/","https://example.invalid/","http://automationexercise.com/","https://automationexercise.com:444/","https://x@automationexercise.com/"])
def test_origin_change_stops_admission(profile,target):
    d=Driver(profile);a=d.qa_consent_approval;a.admit_navigation(d)
    d.current_url=target
    with pytest.raises(ConsentBlocked):a.admit_navigation(d)


def test_same_profile_checked_at_every_admission(profile,tmp_path):
    d=Driver(profile);a=d.qa_consent_approval;a.admit_navigation(d)
    other=tmp_path/"ae-qa-consent-other";other.mkdir()
    d.capabilities["chrome"]["userDataDir"]=str(other)
    d.current_url="https://automationexercise.com/"
    with pytest.raises(ConsentBlocked):a.admit_navigation(d)


def test_prior_privacy_or_navigation_hold_is_not_retried(profile):
    d=Driver(profile);d.qa_consent_blocked=True
    with pytest.raises(ConsentBlocked):d.qa_consent_approval.admit_navigation(d)


def test_page_origin_recheck_latches_profile_mismatch(profile,tmp_path):
    d=Driver(profile);d.current_url="https://automationexercise.com/products"
    Page(d).assert_origin()
    other=tmp_path/"ae-qa-consent-other";other.mkdir()
    d.capabilities["chrome"]["userDataDir"]=str(other)
    with pytest.raises(ConsentBlocked):Page(d).assert_origin()
    assert d.qa_navigation_halted and d.qa_consent_blocked


def test_pacing_increases_programmatic_action_interval(monkeypatch):
    monkeypatch.setattr(settings,"_MIN_INTERVAL",1.15)
    settings.enable_readonly_batch_pacing()
    assert settings._MIN_INTERVAL==2.0
