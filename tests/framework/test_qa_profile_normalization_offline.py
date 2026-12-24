"""Focused local checks for V6 startup normalization, no actual browser/network."""
import pytest
from selenium.common.exceptions import WebDriverException
from pages.consent import normalize_qa_profile

pytestmark=pytest.mark.offline


class Driver:
    def __init__(self,profile,start):
        self.capabilities={"chrome":{"userDataDir":str(profile)}}
        self.current_url=start
        self.navigations=[]
        self.after=None
    def get(self,url):
        self.navigations.append(url)
        assert url=="about:blank"
        if self.after:self.after()
        else:self.current_url=url


@pytest.fixture
def profile(tmp_path):
    p=tmp_path/"ae-qa-consent-example";p.mkdir();return p


@pytest.mark.parametrize("initial",["about:blank","data:,"])
def test_already_blank_does_not_navigate(profile,initial):
    driver=Driver(profile,initial)
    assert normalize_qa_profile(driver,profile) and driver.navigations==[]


@pytest.mark.parametrize("start",["chrome://newtab/","chrome://new-tab-page/"])
def test_nonblank_start_normalizes_locally(profile,start):
    driver=Driver(profile,start)
    assert normalize_qa_profile(driver,profile)
    assert driver.navigations==["about:blank"] and driver.current_url=="about:blank"


def test_profile_mismatch_blocks_before_any_navigation(profile,tmp_path):
    another=tmp_path/"ae-qa-consent-other";another.mkdir()
    driver=Driver(another,"chrome://newtab/")
    assert not normalize_qa_profile(driver,profile)
    assert driver.navigations==[]


def test_profile_changes_after_local_navigation(profile,tmp_path):
    another=tmp_path/"ae-qa-consent-other";another.mkdir()
    driver=Driver(profile,"chrome://newtab/")
    def drift():
        driver.current_url="about:blank"
        driver.capabilities["chrome"]["userDataDir"]=str(another)
    driver.after=drift
    assert not normalize_qa_profile(driver,profile)
    assert driver.navigations==["about:blank"]


def test_unexpected_post_navigation_document_blocks(profile):
    driver=Driver(profile,"chrome://newtab/")
    driver.after=lambda: None
    assert not normalize_qa_profile(driver,profile)
    assert driver.navigations==["about:blank"]


def test_local_navigation_failure_blocks(profile):
    driver=Driver(profile,"chrome://newtab/")
    def failure():raise WebDriverException("test double")
    driver.after=failure
    assert not normalize_qa_profile(driver,profile)
    assert driver.navigations==["about:blank"]


@pytest.mark.parametrize("start",["chrome://settings/","https://example.invalid/","http://localhost/","data:text/html,test"])
def test_unknown_startup_is_held_without_any_navigation(profile,start,capsys):
    driver=Driver(profile,start)
    assert not normalize_qa_profile(driver,profile)
    assert driver.navigations==[]
    out=capsys.readouterr().out
    assert "HOLD" in out and start not in out
