"""Offline behavior checks for infrastructure; NOT Selenium UI test results."""
import pytest
from pages.base import Page
from pages.catalog import price_value
from support.accounts import Account
from support.settings import BASE_URL


@pytest.mark.offline
@pytest.mark.parametrize("price,expected",[("Rs. 500",500),("Rs. 1,250",1250),("Rs. 0",0)])
def test_price_parser(price,expected):
    assert price_value(price)==expected


@pytest.mark.offline
def test_invalid_price_is_not_silently_zero():
    with pytest.raises(ValueError):
        price_value("Not available")


@pytest.mark.offline
@pytest.mark.parametrize("path",["https://example.com","//example.com","products"])
def test_open_external_or_invalid_path_is_rejected_without_driver_access(path):
    # The locator/wait object creation does not launch a browser.
    with pytest.raises(ValueError):
        Page(None).visit(path)


@pytest.mark.offline
def test_account_factory_uses_unique_reserved_domain_and_redacts_repr():
    first,second=Account.fresh(),Account.fresh()
    assert first.email != second.email and first.password != second.password
    assert first.email.endswith("@example.invalid")
    assert first.password not in repr(first) and first.email not in repr(first)
    assert BASE_URL == "https://automationexercise.com"

@pytest.mark.offline
@pytest.mark.parametrize("action,args", [
    pytest.param("fill",("#email","synthetic"),id="fill"),
    pytest.param("click",("#submit",),id="click"),
    pytest.param("select",("#country","Canada"),id="select"),
])
def test_review_action_rejects_foreign_origin(action,args):
    from types import SimpleNamespace
    foreign=SimpleNamespace(current_url="https://example.invalid/")
    with pytest.raises(AssertionError,match="authorized HTTPS"):
        getattr(Page(foreign),action)(*args)

@pytest.mark.offline
def test_review_private_recovery_permissions_and_cleanup(tmp_path):
    import json, os, stat
    from support.recovery import RecoveryRecord
    if os.name!="posix":
        pytest.skip("Owner-only POSIX permission semantics required")
    root=tmp_path/"private"
    fixture=Account.fresh()
    record=RecoveryRecord.prepare(**fixture.login_fields(),root=root)
    path,=root.iterdir()
    assert stat.S_IMODE(root.stat().st_mode)==0o700
    assert stat.S_IMODE(path.stat().st_mode)==0o600
    payload=json.loads(path.read_text())
    assert payload["email"]==fixture.email and payload["password"]==fixture.password
    assert fixture.password not in repr(record)
    # This is an inert local fixture, not evidence of remote deletion.
    record.confirm_cleaned()
    assert not list(root.iterdir())


@pytest.mark.offline
def test_review_recovery_declines_non_synthetic_identity(tmp_path):
    from support.recovery import RecoveryRecord,RecoveryUnavailable
    with pytest.raises(RecoveryUnavailable):
        RecoveryRecord.prepare("not-owned@example.invalid","dummy",root=tmp_path/"private")
    assert not (tmp_path/"private").exists()
