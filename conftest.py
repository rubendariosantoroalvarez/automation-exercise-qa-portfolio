"""Safe test policy: opt in to live traffic and synthetic account mutations."""
from pathlib import Path
import re
from urllib.parse import urlparse

import pytest

from support.settings import REPORT_DIR
from support.qa_groups import QA_GROUPS
from support.reproduction_groups import REPRO_GROUPS
from support.negative_auth import NEGATIVE_AUTH_NODES, NEGATIVE_AUTH_GROUPS
from support.guest_cart import GUEST_CART_GROUPS
from support.owned_ui import OWN_UI_GROUPS

QA_NAV_BATCH_NODES = (
    "tests/ui/test_navigation.py::test_navigation_from_home[UI-002-products]",
    "tests/ui/test_navigation.py::test_navigation_from_home[UI-003-empty-cart]",
    "tests/ui/test_navigation.py::test_navigation_from_home[UI-004-login]",
    "tests/ui/test_navigation.py::test_navigation_from_home[UI-005-test-cases]",
    "tests/ui/test_navigation.py::test_navigation_from_home[UI-006-api-docs]",
    "tests/ui/test_navigation.py::test_ui_008_featured_product_matches_detail",
)


def pytest_addoption(parser):
    group = parser.getgroup("automation-exercise")
    group.addoption("--live", action="store_true", help="Enable tests against the practice site")
    group.addoption("--allow-write", action="store_true", help="Enable synthetic account tests (only with --live)")
    group.addoption("--max-live-cases", type=int, default=12, help="Maximum selected live test cases per invocation")
    group.addoption("--allow-qa-consent", action="store_true", help="Explicit consent for one UI-001 in a dedicated temporary QA profile only")
    group.addoption("--qa-consent-nav-batch", action="store_true", help="Exactly six audited read-only navigation cases; explicit QA consent and fail-fast required")
    group.addoption("--qa-consent-group", choices=tuple(QA_GROUPS), default=None, help="One named exact audited read-only group (max eight), explicit QA consent and fail-fast required")
    group.addoption("--qa-regression-group", choices=tuple(REPRO_GROUPS), default=None, help="Future explicitly authorized read-only regression only; exact eight nodes, QA consent, fail-fast")
    group.addoption("--qa-negative-auth", choices=tuple(NEGATIVE_AUTH_GROUPS), default=None, help="One exact negative-auth group, separate fresh profiles; explicit opt-in")
    group.addoption("--qa-guest-cart-group", choices=tuple(GUEST_CART_GROUPS), default=None, help="Exact audited guest cart group, independent profiles and verified cart cleanup")
    group.addoption("--qa-own-account-group", choices=tuple(OWN_UI_GROUPS), default=None, help="Separate exact owned UI cases with recovery and explicit consent/write opt-in")
    group.addoption("--headed", action="store_true", help="Show the local Selenium browser")
    group.addoption("--strict-browser", action="store_true", help="Treat browser setup failure as an error (CI)")


def pytest_configure(config):
    consent = config.getoption("--allow-qa-consent")
    nav_batch = config.getoption("--qa-consent-nav-batch")
    named = config.getoption("--qa-consent-group")
    regression=config.getoption("--qa-regression-group")
    negative=config.getoption("--qa-negative-auth")
    cart=config.getoption("--qa-guest-cart-group")
    own=config.getoption("--qa-own-account-group")
    if nav_batch or named or (consent and not (negative or cart or own or regression)):
        raise pytest.UsageError("Read-only QA scope completed; only exact separate stateful scopes admitted")
    if sum(bool(x) for x in (nav_batch,named,negative,cart,own,regression)) > 1:
        raise pytest.UsageError("Select exactly one QA navigation batch, named group or negative-auth scope")
    batch = bool(nav_batch or named or negative or cart or own or regression)
    limit = len(REPRO_GROUPS[regression]) if regression else len(OWN_UI_GROUPS[own]) if own else len(GUEST_CART_GROUPS[cart]) if cart else len(NEGATIVE_AUTH_GROUPS[negative]) if negative else len(QA_GROUPS[named]) if named else (6 if nav_batch else 1)
    if batch and not consent:
        raise pytest.UsageError("QA navigation batch requires explicit --allow-qa-consent")
    if consent:
        if not config.getoption("--live") or bool(config.getoption("--allow-write"))!=bool(own):
            raise pytest.UsageError("QA consent requires --live; --allow-write required only with exact owned UI group")
        if config.getoption("--max-live-cases") != limit:
            raise pytest.UsageError("QA consent requires exact live budget for the selected scope")
        if batch and config.option.maxfail != 1:
            raise pytest.UsageError("QA navigation batch requires fail-fast -x")
    if config.getoption("--allow-write"):
        raise pytest.UsageError("Final stateful continuation retired; live writes withheld even with flag. Historical versions require new authorization and review.")
    if not 1 <= config.getoption("--max-live-cases") <= 100:
        raise pytest.UsageError("--max-live-cases must be between 1 and 100")
    if config.getoption("--live") and getattr(config.option, "numprocesses", None) not in (None, 0, "0"):
        raise pytest.UsageError("Live tests must run serially; do not use pytest-xdist")


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    if config.getoption("--allow-qa-consent"):
        named=config.getoption("--qa-consent-group")
        regression=config.getoption("--qa-regression-group")
        negative=config.getoption("--qa-negative-auth")
        cart=config.getoption("--qa-guest-cart-group")
        own=config.getoption("--qa-own-account-group")
        allowed=REPRO_GROUPS[regression] if regression else OWN_UI_GROUPS[own] if own else GUEST_CART_GROUPS[cart] if cart else NEGATIVE_AUTH_GROUPS[negative] if negative else QA_GROUPS[named] if named else QA_NAV_BATCH_NODES if config.getoption("--qa-consent-nav-batch") else ("tests/ui/test_navigation.py::test_ui_001_home_heading",)
        if tuple(item.nodeid for item in items) != allowed or any(bool(item.get_closest_marker("write")) != bool(own) for item in items) or any(bool(item.get_closest_marker("stateful_auth")) != bool(negative) for item in items) or any(bool(item.get_closest_marker("stateful_cart")) != bool(cart) for item in items):
            raise pytest.UsageError("QA consent selection must match the exact authorized read-only node allowlist")
    admitted = 0
    for item in items:
        if not item.get_closest_marker("live"):
            if item.get_closest_marker("write"):
                raise pytest.UsageError(f"write case must also be marked live: {item.nodeid}")
            continue
        if not config.getoption("--live"):
            item.add_marker(pytest.mark.skip(reason="live site disabled; use --live"))
        elif item.get_closest_marker("stateful_auth") and not config.getoption("--qa-negative-auth"):
            item.add_marker(pytest.mark.skip(reason="negative auth requires explicit separate QA scope"))
        elif item.get_closest_marker("stateful_cart") and not config.getoption("--qa-guest-cart-group"):
            item.add_marker(pytest.mark.skip(reason="guest cart requires explicit separate QA scope"))
        elif item.get_closest_marker("write") and item.get_closest_marker("ui") and not config.getoption("--qa-own-account-group"):
            item.add_marker(pytest.mark.skip(reason="owned UI requires explicit separate QA lifecycle scope"))
        elif item.get_closest_marker("write"):
            item.add_marker(pytest.mark.skip(reason="Final stateful continuation retired; live mutations withheld"))
        elif admitted >= config.getoption("--max-live-cases"):
            item.add_marker(pytest.mark.skip(reason="live-case request budget reached"))
        else:
            admitted += 1


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = yield
    report = result.get_result()
    if item.config.getoption("--qa-negative-auth") and (report.failed or report.skipped):
        item.config.qa_negative_halted = True
    if item.config.getoption("--qa-guest-cart-group") and (report.failed or report.skipped):
        item.config.qa_guest_cart_halted = True
    if item.config.getoption("--qa-own-account-group") and (report.failed or report.skipped):
        item.config.qa_owned_ui_halted = True
    if not report.failed:
        return
    if item.config.getoption("--qa-negative-auth") or item.config.getoption("--qa-guest-cart-group") or item.config.getoption("--qa-own-account-group"):
        report.sections.append(("Evidence","Stateful screenshot withheld; no DOM changes before cleanup"))
        return
    driver = item.funcargs.get("driver")
    if driver is None:
        return
    # Redact credential fields and displayed account/address data after a failure.
    # Do not publish DOM, HTTP bodies, cookie values, or any secret.
    try:
        url=urlparse(driver.current_url)
        if url.scheme!="https" or url.hostname not in {"automationexercise.com","www.automationexercise.com"} or url.port not in {None,443}:
            report.sections.append(("Evidence", "Screenshot withheld outside practice origin"))
            return
        driver.execute_script("""
          document.querySelectorAll('input, textarea, #address_delivery, #address_invoice, .shop-menu a[href="/logout"], .shop-menu a[href="/delete_account"], .shop-menu a:has(b)').forEach(e => {
              e.style.visibility = 'hidden';
          });
        """)
        screenshot_dir = REPORT_DIR / "screenshots"
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        name = re.sub(r"[^a-zA-Z0-9._-]+", "_", item.nodeid)[:190]
        driver.save_screenshot(str(screenshot_dir / (name + "-" + report.when + ".png")))
    except Exception:
        # Keep the original assertion/failure intact if evidence capture fails.
        report.sections.append(("Evidence", "Screenshot unavailable or privacy scrub failed"))
