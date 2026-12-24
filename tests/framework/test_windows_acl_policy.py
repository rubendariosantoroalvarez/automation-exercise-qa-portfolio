"""Pure local checks of Windows ACL policy; NOT native Windows proof."""
import os
import pytest
from support.windows_recovery import (
    Ace, descriptor_allowed, native_path_allowed, WindowsAclUnavailable,
    windows_store, DACL_PRESENT, DACL_DEFAULTED, DACL_PROTECTED, FILE_ALL_ACCESS,
)

pytestmark=pytest.mark.offline
SID="S-1-5-21-1-2-3-1000"
OTHER="S-1-5-21-4-5-6-1000"
CONTROL=DACL_PRESENT|DACL_PROTECTED
GOOD=Ace(0,0,FILE_ALL_ACCESS,SID)


def test_exact_protected_owner_only_policy():
    assert descriptor_allowed(SID,SID,CONTROL,[GOOD])


@pytest.mark.parametrize("owner,control,aces",[
    pytest.param(OTHER,CONTROL,[GOOD],id="different-owner"),
    pytest.param(SID,DACL_PRESENT,[GOOD],id="inheritance-enabled"),
    pytest.param(SID,DACL_PROTECTED,[GOOD],id="missing-dacl"),
    pytest.param(SID,CONTROL|DACL_DEFAULTED,[GOOD],id="defaulted-dacl"),
    pytest.param(SID,CONTROL,[],id="empty-acl"),
    pytest.param(SID,CONTROL,[GOOD,Ace(0,0,FILE_ALL_ACCESS,OTHER)],id="extra-principal"),
    pytest.param(SID,CONTROL,[Ace(0,0,FILE_ALL_ACCESS,OTHER)],id="wrong-sid"),
    pytest.param(SID,CONTROL,[Ace(0,0x10,FILE_ALL_ACCESS,SID)],id="inherited-ace"),
    pytest.param(SID,CONTROL,[Ace(0,3,FILE_ALL_ACCESS,SID)],id="inheritance-flags"),
    pytest.param(SID,CONTROL,[Ace(0,0,0x80,SID)],id="partial-rights"),
    pytest.param(SID,CONTROL,[Ace(1,0,FILE_ALL_ACCESS,SID)],id="unexpected-ace-type"),
])
def test_policy_rejects_nonexact_descriptors(owner,control,aces):
    assert not descriptor_allowed(owner,SID,control,aces)


@pytest.mark.parametrize("path,expected",[
    pytest.param(r"C:\QA\reports\private-recovery",True,id="drive-local"),
    pytest.param(r"\\server\share\private",False,id="unc"),
    pytest.param(r"C:\QA\..\private",False,id="traversal"),
    pytest.param(r"C:\QA\private:stream",False,id="ads"),
    pytest.param(r"C:relative",False,id="drive-relative"),
    pytest.param(r"\\?\C:\QA\private",False,id="device-prefix"),
])
def test_windows_path_policy(path,expected):
    assert native_path_allowed(path)==expected


def test_opt_in_required_even_before_native_call(monkeypatch):
    monkeypatch.delenv("AE_WINDOWS_RECOVERY_OPT_IN",raising=False)
    with pytest.raises(WindowsAclUnavailable,match="opt-in"):
        windows_store()


def test_non_windows_cannot_claim_acl_proof(monkeypatch):
    if os.name=="nt":
        pytest.skip("This is a non-Windows policy check, not native evidence")
    monkeypatch.setenv("AE_WINDOWS_RECOVERY_OPT_IN","1")
    with pytest.raises(WindowsAclUnavailable,match="native Windows proof"):
        windows_store()
