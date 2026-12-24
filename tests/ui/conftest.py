"""Selenium sessions are serial, isolated and use only synthetic account data."""
import os
from pathlib import Path
import shutil
import tempfile

import pytest
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import WebDriverException

from support.accounts import Account
from pages.base import Page
from pages.consent import ConsentBlocked, QAConsentApproval, normalize_qa_profile
from support.recovery import RecoveryRecord, RecoveryUnavailable
from support.settings import pace, BASE_URL, enable_readonly_batch_pacing
from support.qa_groups import QA_GROUPS, prepare_group_root
from support.reproduction_groups import REPRO_GROUPS, prepare_reproduction_root
from support.negative_auth import NegativeAuthBlocked
from support.guest_cart import GuestCartSession, GuestCartBlocked
from pages.cart import Cart
from pages.auth import Auth
from support.owned_ui import OwnedUISession, OwnedUIBlocked, require_no_pending_recovery, pre_record_anonymous_ready
from support.stateful_global import require_global_stateful_clearance,GlobalStatefulHold


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    result=yield
    if result.excinfo and isinstance(result.excinfo[1],(ConsentBlocked,NegativeAuthBlocked,GuestCartBlocked,OwnedUIBlocked)):
        result.force_exception(pytest.skip.Exception(str(result.excinfo[1])))


def _browser_scope(fixture_name, config):
    return "function" if config.getoption("--qa-negative-auth") or config.getoption("--qa-guest-cart-group") or config.getoption("--qa-own-account-group") else "session"


@pytest.fixture(scope=_browser_scope)
def browser_session(pytestconfig):
    negative=pytestconfig.getoption("--qa-negative-auth")
    cart_group=pytestconfig.getoption("--qa-guest-cart-group")
    own_group=pytestconfig.getoption("--qa-own-account-group")
    if own_group and getattr(pytestconfig,"qa_owned_ui_halted",False):
        pytest.skip("OWN_UI_BLOCKED: previous case held; no further profile or site action")
    if cart_group and getattr(pytestconfig,"qa_guest_cart_halted",False):
        pytest.skip("GUEST_CART_BLOCKED: previous case held; no further profile or site action")
    if negative and getattr(pytestconfig,"qa_negative_halted",False):
        pytest.skip("NEGATIVE_AUTH_BLOCKED: previous case held; no further profile or site action")
    if negative or cart_group or own_group:
        try:require_global_stateful_clearance()
        except GlobalStatefulHold as error:pytest.skip(str(error))
    options = webdriver.ChromeOptions()
    if not pytestconfig.getoption("--headed"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-background-networking")
    options.add_argument("--disable-component-update")
    options.add_argument("--no-first-run")
    if os.getenv("AE_CHROME_BINARY"):
        options.binary_location = os.environ["AE_CHROME_BINARY"]
    if os.getenv("AE_PROXY_SERVER"):
        options.add_argument("--proxy-server=" + os.environ["AE_PROXY_SERVER"])
    driver_path = os.getenv("AE_CHROMEDRIVER")
    service = Service(executable_path=driver_path) if driver_path else Service()
    dedicated = None
    named=pytestconfig.getoption("--qa-consent-group")
    regression=pytestconfig.getoption("--qa-regression-group")
    batch=bool(pytestconfig.getoption("--qa-consent-nav-batch") or named or regression)
    if batch or negative or cart_group or own_group:
        enable_readonly_batch_pacing()
    if pytestconfig.getoption("--allow-qa-consent"):
        dedicated = Path(tempfile.mkdtemp(prefix="ae-qa-consent-")).resolve(strict=True)
        if any(dedicated.iterdir()):
            pytest.fail("QA consent profile not newly empty",pytrace=False)
        options.add_argument("--user-data-dir=" + str(dedicated))
    try:
        browser = webdriver.Chrome(options=options, service=service)
    except WebDriverException as e:
        if pytestconfig.getoption("--strict-browser"):
            raise RuntimeError(f"Browser/driver setup unavailable ({type(e).__name__})") from None
        pytest.skip(f"Browser/driver setup unavailable ({type(e).__name__})")
    try:
        browser.set_page_load_timeout(35)
        if dedicated is not None:
            if not normalize_qa_profile(browser,dedicated):
                pytest.skip("CONSENT_BLOCKED: dedicated profile could not establish verified local blank; no site navigation")
            browser.qa_consent_approval=QAConsentApproval(dedicated,batch=batch,limit=len(REPRO_GROUPS[regression]) if regression else len(QA_GROUPS[named]) if named else 6)
            browser.qa_negative_authorized=bool(negative)
            print("QA_PROFILE: dedicated profile verified at local blank")
            # The first authorized read-only case performs site navigation from blank.
        else:
            pace()
            browser.get(BASE_URL)
        yield browser
    finally:
        browser.quit()
        if dedicated is not None:
            owner=getattr(browser,"qa_owned_ui_session",None)
            if owner is not None and owner.pending:
                pytest.fail("OWN_UI_BLOCKED: private recovery unconfirmed; dedicated QA profile retained locally",pytrace=False)
            guest=getattr(browser,"qa_guest_cart_session",None)
            if guest is not None and guest.pending:
                pytest.fail("GUEST_CART_BLOCKED: own cart cleanup unconfirmed; dedicated QA profile retained locally",pytrace=False)
            # Never remove a profile before normal quit; if cleanup is blocked, report and retain.
            try:
                shutil.rmtree(dedicated)
                print("QA_PROFILE: normal quit returned; dedicated temporary profile removed")
            except OSError:
                pytest.fail("Temporary QA profile cleanup could not be confirmed",pytrace=False)


@pytest.fixture
def driver(browser_session,pytestconfig,request):
    # A new empty cookie jar gives each test its own shopping session.
    browser = browser_session
    if getattr(browser, "qa_consent_blocked", False):
        pytest.skip("CONSENT_BLOCKED: privacy prompt remains; no further site actions")
    if getattr(browser, "qa_navigation_halted", False):
        pytest.skip("UI navigation availability circuit opened; no retry")
    approval=getattr(browser,"qa_consent_approval",None)
    if isinstance(approval,QAConsentApproval):
        # Shared state only inside exact authorized navigation batch; no cookie/storage reads or edits.
        try:
            approval.admit_navigation(browser)
            named=pytestconfig.getoption("--qa-consent-group")
            cart_group=pytestconfig.getoption("--qa-guest-cart-group")
            own_group=pytestconfig.getoption("--qa-own-account-group")
            if pytestconfig.getoption("--qa-negative-auth") or cart_group or own_group:
                Page(browser).visit("/")  # one root setup, no UI001 assertion
            elif pytestconfig.getoption("--qa-regression-group"):
                prepare_reproduction_root(pytestconfig.getoption("--qa-regression-group"),approval.admissions,Page(browser).visit)
            elif named:
                prepare_group_root(named,approval.admissions,Page(browser).visit)
        except ConsentBlocked as error:
            pytest.skip(str(error))
        if own_group:
            try:
                pre_record_anonymous_ready(Page(browser))
            except OwnedUIBlocked as error:
                pytest.skip(str(error))
            account=Account.fresh()
            try:
                require_no_pending_recovery(Path("reports"))
                record=RecoveryRecord.prepare(**account.login_fields())
            except (RecoveryUnavailable,OSError):
                pytest.skip("OWN_UI_BLOCKED: private recovery unavailable; mutation withheld")
            owner=OwnedUISession(request.node.nodeid,account,record)
            browser.qa_owned_ui_session=owner
            try:
                owner.prepare(Page(browser))
                yield browser
            finally:
                owner.finish(Page(browser),Cart(browser),Auth(browser))
            return
        if cart_group:
            guest=GuestCartSession.from_node(request.node.nodeid)
            browser.qa_guest_cart_session=guest
            cart=Cart(browser)
            try:
                guest.prepare(cart)
            except GuestCartBlocked as error:
                pytest.skip(str(error))
            try:
                yield browser
            finally:
                guest.finish(cart)
            return
        yield browser
        return
    url=urlparse(browser.current_url)
    if url.scheme != "https" or url.hostname not in {"automationexercise.com","www.automationexercise.com"} or url.port not in {None,443}:
        browser.qa_navigation_halted = True
        pytest.skip("Outside permitted practice origin; no browser action")
    browser.delete_all_cookies()
    browser.execute_script("try { localStorage.clear(); sessionStorage.clear(); } catch (_) {}")
    yield browser


@pytest.fixture
def owned_account(driver):
    owner=getattr(driver,"qa_owned_ui_session",None)
    if not isinstance(owner,OwnedUISession):
        pytest.skip("OWN_UI_BLOCKED: separate own-case authorization required")
    return owner.account
