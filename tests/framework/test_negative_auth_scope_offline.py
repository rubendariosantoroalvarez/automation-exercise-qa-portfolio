"""Synthetic negative auth policy and fail-closed one-submit gate, no site."""
import re
import pytest
from pages.consent import QAConsentApproval
from support.negative_auth import negative_fields,submit_negative_once,NegativeAuthBlocked

pytestmark=pytest.mark.offline


@pytest.mark.parametrize("case",["UI-010","UI-011","UI-014"])
def test_unique_reserved_email_for_valid_format(case):
    one,two=negative_fields(case),negative_fields(case)
    assert re.fullmatch(r"qa-negative-[a-f0-9]{32}@example[.]invalid",one.email)
    assert one.email!=two.email and one.email not in repr(one)


@pytest.mark.parametrize("case,email,value",[("UI-012","",None),("UI-013","not-an-email",None),("UI-015","invalid-email","Portfolio QA")])
def test_intentional_invalid_fields(case,email,value):
    fields=negative_fields(case)
    assert fields.email==email and (value is None or fields.value==value)


class FakePage:
    def __init__(self,tmp_path):
        profile=tmp_path/"ae-qa-consent-example";profile.mkdir()
        class Driver:
            current_url="https://automationexercise.com/login"
            qa_negative_authorized=True
        self.driver=Driver()
        self.driver.qa_consent_approval=QAConsentApproval(profile,admissions=1)
        self.calls=[]
        self.unexpected=False
        self.after=None
        self.fills={}
        self.evidence=None
        self.driver.execute_script=lambda *_:self.evidence
    def assert_origin(self):pass
    def require_clear_consent(self):pass
    def exists(self,selector):
        return selector in {"[data-qa='login-button']","[data-qa='signup-button']"} or (self.unexpected and "logout" in selector)
    def fill(self,selector,value):
        self.fills[selector]=value
        return self
    def visible(self,selector):
        page=self
        class Node:
            def is_displayed(self):return True
            def is_enabled(self):return True
            def click(self):
                page.calls.append(selector)
                if page.after:page.after()
        return Node()


def evidence_for(case):
    kind="login" if int(case[3:])<=13 else "signup"
    first_invalid=case in {"UI-012","UI-013","UI-014"}
    valid=case=="UI-010"
    return dict(values_equal=True,named_controls_exact=True,expected_signup_type_confirmed=True,same_form=True,submit_button=True,action="https://automationexercise.com/"+kind,method="post",
        target="",form_target="",button_target="",base_target="",native_validation=True,
        first_type="email" if kind=="login" else "text",second_type="password" if kind=="login" else "email",
        first_valid=valid or not first_invalid,second_valid=valid or first_invalid,
        field_valid=valid,field_will_validate=True,missing=case in {"UI-011","UI-012","UI-014"},
        mismatch=case in {"UI-013","UI-015"},invalid_count=0 if valid else 1,only_field_invalid=not valid)


@pytest.mark.parametrize("case",["UI-010","UI-014"])
def test_exactly_one_submission_then_second_blocked(tmp_path,case,monkeypatch):
    monkeypatch.setattr("support.negative_auth.pace",lambda:None)
    p=FakePage(tmp_path);p.evidence=evidence_for(case)
    submit_negative_once(p,case)
    assert len(p.calls)==1
    with pytest.raises(NegativeAuthBlocked):submit_negative_once(p,case)
    assert len(p.calls)==1


@pytest.mark.parametrize("reason",["unauthorized","wrong_path","logged_in","unadmitted","shared_batch","unknown_case"])
def test_precondition_block_has_no_form_action(tmp_path,reason):
    p=FakePage(tmp_path);case="UI-010"
    if reason=="unauthorized":p.driver.qa_negative_authorized=False
    elif reason=="wrong_path":p.driver.current_url="https://automationexercise.com/signup"
    elif reason=="logged_in":p.unexpected=True
    elif reason=="unadmitted":p.driver.qa_consent_approval.admissions=0
    elif reason=="shared_batch":p.driver.qa_consent_approval.batch=True
    else:case="UI-999"
    with pytest.raises(NegativeAuthBlocked):submit_negative_once(p,case)
    assert not p.calls


def test_unexpected_post_submit_state_holds_without_retry(tmp_path,monkeypatch):
    monkeypatch.setattr("support.negative_auth.pace",lambda:None)
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010");p.after=lambda:setattr(p,"unexpected",True)
    with pytest.raises(NegativeAuthBlocked):submit_negative_once(p,"UI-010")
    with pytest.raises(NegativeAuthBlocked):submit_negative_once(p,"UI-010")
    assert len(p.calls)==1 and p.driver.qa_negative_submitted


def test_ordinary_live_collection_marks_negative_node_skipped_without_opt_in(pytestconfig):
    from pathlib import Path
    root_conftest=Path(__file__).resolve().parents[2]/"conftest.py"
    # Resolve by canonical module file rather than an ambiguous module name
    # or a platform-dependent plugin registration key.
    plugins=[p for p in pytestconfig.pluginmanager.get_plugins()
             if getattr(p,"__file__",None) and Path(p.__file__).resolve()==root_conftest]
    assert len(plugins)==1, "Canonical root collection policy plugin not uniquely loaded"
    plugin=plugins[0]
    pytest_collection_modifyitems=plugin.pytest_collection_modifyitems
    class Config:
        def getoption(self,name):return {"--live":True,"--allow-qa-consent":False,"--qa-negative-auth":False,"--max-live-cases":6}.get(name,False)
    class Item:
        nodeid="negative-case"
        def __init__(self):self.markers=[]
        def get_closest_marker(self,name):
            return name in {"live","stateful_auth"}
        def add_marker(self,mark):self.markers.append(mark)
    item=Item();pytest_collection_modifyitems(Config(),[item])
    assert len(item.markers)==1 and item.markers[0].name=="skip"
    assert "explicit separate QA scope" in item.markers[0].kwargs["reason"]


@pytest.mark.parametrize("case",["UI-010","UI-011","UI-012","UI-013","UI-014","UI-015"])
def test_each_exact_native_form_evidence(case,tmp_path,monkeypatch):
    monkeypatch.setattr("support.negative_auth.pace",lambda:None)
    p=FakePage(tmp_path);p.evidence=evidence_for(case)
    submit_negative_once(p,case)
    assert len(p.fills)==2 and len(p.calls)==1


@pytest.mark.parametrize("field,bad",[
    ("action","https://example.invalid/login"),("action","https://automationexercise.com/signup"),
    ("method","get"),("target","_blank"),("base_target","_blank"),("button_target","newtab"),
    ("form_target","_blank"),("native_validation",False),("same_form",False),("submit_button",False),
    ("field_will_validate",False),("field_valid",True),("only_field_invalid",False),
    ("invalid_count",2),("missing",False),("mismatch",True),("first_valid",False),
])
def test_bad_native_form_evidence_holds_before_click(tmp_path,field,bad):
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-011");p.evidence[field]=bad
    with pytest.raises(NegativeAuthBlocked,match="no submit"):submit_negative_once(p,"UI-011")
    assert len(p.fills)==2 and p.calls==[] and not getattr(p.driver,"qa_negative_submitted",False)


def test_native_form_changed_during_pacing_holds(tmp_path,monkeypatch):
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010")
    monkeypatch.setattr("support.negative_auth.pace",lambda:p.evidence.update(action="https://example.invalid/login"))
    with pytest.raises(NegativeAuthBlocked,match="changed"):submit_negative_once(p,"UI-010")
    assert not p.calls


def test_invalid_valid_form_probe_never_clicks(tmp_path):
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010");p.evidence["invalid_count"]=1
    with pytest.raises(NegativeAuthBlocked,match="no submit"):submit_negative_once(p,"UI-010")
    assert not p.calls


def test_post_click_validation_property_does_not_dispatch_check_validity(tmp_path):
    from support.negative_auth import negative_field_invalid
    p=FakePage(tmp_path)
    seen=[]
    def execute(script,element):
        seen.append(script)
        return True
    p.driver.execute_script=execute
    assert negative_field_invalid(p,"[data-qa='login-email']")
    assert len(seen)==1 and "validity.valid" in seen[0] and "checkValidity" not in seen[0]


@pytest.mark.parametrize("reason",["values_equal","named_controls_exact"])
def test_synthetic_value_or_named_control_mismatch_holds_before_click(tmp_path,reason):
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010");p.evidence[reason]=False
    with pytest.raises(NegativeAuthBlocked,match="no submit"):submit_negative_once(p,"UI-010")
    assert not p.calls


def test_synthetic_values_only_used_in_boolean_comparison_and_recheck(tmp_path,monkeypatch,capsys):
    monkeypatch.setattr("support.negative_auth.pace",lambda:None)
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010")
    calls=[]
    def execute(script,*args):
        calls.append((script,args))
        return p.evidence
    p.driver.execute_script=execute
    submit_negative_once(p,"UI-010")
    assert len(calls)==2
    for script,args in calls:
        assert args[-3]==p.fills["[data-qa='login-email']"] and args[-2]==p.fills["[data-qa='login-password']"]
        assert "a.value===expectedFirst && b.value===expectedSecond" in script
        assert "values_equal:" in script and "named_controls_exact:" in script
    assert all(value not in capsys.readouterr().out for value in p.fills.values())


def test_synthetic_value_changed_during_pacing_holds(tmp_path,monkeypatch):
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010")
    monkeypatch.setattr("support.negative_auth.pace",lambda:p.evidence.update(values_equal=False))
    with pytest.raises(NegativeAuthBlocked,match="changed"):submit_negative_once(p,"UI-010")
    assert not p.calls


def test_stage_markers_distinguish_pre_click_and_return_without_values(tmp_path,monkeypatch,capsys):
    monkeypatch.setattr("support.negative_auth.pace",lambda:None)
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-010")
    submit_negative_once(p,"UI-010")
    output=capsys.readouterr().out
    for marker in ("before-fill anonymous forms confirmed","before-click anonymous forms confirmed","click-about-to-dispatch","native-click-returned","after-click anonymous forms confirmed"):
        assert marker in output
    assert all(value not in output for value in p.fills.values())


def test_initial_visible_form_timeout_is_pre_fill_hold(tmp_path,capsys):
    from selenium.common.exceptions import TimeoutException
    p=FakePage(tmp_path);p.visible=lambda _:(_ for _ in ()).throw(TimeoutException())
    with pytest.raises(NegativeAuthBlocked,match="before-fill"):submit_negative_once(p,"UI-010")
    assert not p.fills and not p.calls
    assert "click-about-to-dispatch" not in capsys.readouterr().out


def test_negative_exact_disjoint_named_groups():
    from support.negative_auth import NEGATIVE_AUTH_GROUPS,NEGATIVE_AUTH_ALL_GROUPS,NEGATIVE_AUTH_NODES
    assert tuple(map(len,NEGATIVE_AUTH_ALL_GROUPS.values()))==(1,3,2) and NEGATIVE_AUTH_GROUPS=={}
    assert tuple(n for group in NEGATIVE_AUTH_ALL_GROUPS.values() for n in group)==NEGATIVE_AUTH_NODES


def test_signup_hidden_type_not_confirmed_holds_before_click(tmp_path):
    p=FakePage(tmp_path);p.evidence=evidence_for("UI-014");p.evidence["expected_signup_type_confirmed"]=False
    with pytest.raises(NegativeAuthBlocked,match="no submit"):submit_negative_once(p,"UI-014")
    assert not p.calls
