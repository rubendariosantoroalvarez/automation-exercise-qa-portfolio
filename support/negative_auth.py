"""One negative auth submission per independently verified synthetic QA profile."""
from dataclasses import dataclass,field
from uuid import uuid4
from urllib.parse import urlparse
from pages.consent import QAConsentApproval
from support.settings import pace
from selenium.common.exceptions import WebDriverException

NEGATIVE_AUTH_NODES=(
    "tests/ui/test_auth_validation.py::test_ui_010_invalid_credentials",
    "tests/ui/test_auth_validation.py::test_login_client_validation[UI-011-missing-password]",
    "tests/ui/test_auth_validation.py::test_login_client_validation[UI-012-missing-email]",
    "tests/ui/test_auth_validation.py::test_login_client_validation[UI-013-malformed-email]",
    "tests/ui/test_auth_validation.py::test_signup_client_validation[UI-014-missing-name]",
    "tests/ui/test_auth_validation.py::test_signup_client_validation[UI-015-malformed-signup-email]",
)
NEGATIVE_AUTH_ALL_GROUPS={
    "negative_login_probe":NEGATIVE_AUTH_NODES[:1],
    "negative_login_validation":NEGATIVE_AUTH_NODES[1:4],
    "negative_signup_validation":NEGATIVE_AUTH_NODES[4:],
}

# All 6 distinct negatives passed in V17. No current live re-admission.
NEGATIVE_AUTH_GROUPS={}



class NegativeAuthBlocked(RuntimeError):
    """No more negative authentication interactions after an uncertain state."""


@dataclass(frozen=True)
class NegativeFields:
    kind: str
    email: str=field(repr=False)
    value: str=field(repr=False)  # Password for login or synthetic name for signup.


def negative_fields(case):
    unique="qa-negative-"+uuid4().hex+"@example.invalid"
    pwd="QA-negative-"+uuid4().hex
    cases={
        "UI-010":NegativeFields("login",unique,pwd),
        "UI-011":NegativeFields("login",unique,""),
        "UI-012":NegativeFields("login","",pwd),
        "UI-013":NegativeFields("login","not-an-email",pwd),
        "UI-014":NegativeFields("signup",unique,""),
        "UI-015":NegativeFields("signup","invalid-email","Portfolio QA"),
    }
    if case not in cases:
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: unknown case")
    return cases[case]


def _anonymous_surface(page,stage):
    driver=page.driver
    actual=urlparse(driver.current_url)
    if actual.path!="/login" or actual.query or actual.fragment:
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: unexpected authentication destination")
    page.require_clear_consent()
    page.assert_origin()
    if any(page.exists(selector) for selector in (".shop-menu a[href='/logout']",".shop-menu a[href='/delete_account']","[data-qa='account-created']","[data-qa='create-account']")):
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: unexpected authenticated or registration state")
    try:
        # Positive evidence, not merely absence of logged-in controls. No form action.
        for selector in ("[data-qa='login-button']","[data-qa='signup-button']"):
            if not page.visible(selector).is_displayed():
                raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: expected anonymous form not visible; "+stage)
    except WebDriverException:
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: expected anonymous visible forms not confirmed; "+stage) from None
    if any(page.exists(selector) for selector in (".shop-menu a[href='/logout']",".shop-menu a[href='/delete_account']","[data-qa='account-created']","[data-qa='create-account']")):
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: authenticated or registration state changed; "+stage)
    print("NEGATIVE_AUTH_STAGE: "+stage+" anonymous forms confirmed")


def native_form_evidence(page,first,second,button,field,expected_first,expected_second,kind):
    # Read-only properties, not checkValidity()/submit(), no values or raw DOM.
    return page.driver.execute_script("""
      const [a,b,button,field,expectedFirst,expectedSecond,kind] = arguments, form=button.form;
      if (!form) return {same_form:false};
      const attr=(name)=>button.hasAttribute(name);
      const effectiveAction=attr('formaction') ? button.formAction : form.action;
      const effectiveMethod=attr('formmethod') ? button.formMethod : form.method;
      const effectiveTarget=attr('formtarget') ? button.formTarget : form.target;
      const base=document.querySelector('base[target]');
      const invalid=Array.from(form.elements).filter(e=>e.willValidate && !e.validity.valid);
      const controls=Array.from(form.elements).filter(e=>!e.matches(':disabled') && e.name);
      const other=controls.filter(e=>e!==a && e!==b);
      const namesOk=a.name===(kind==='login'?'email':'name') && b.name===(kind==='login'?'password':'email');
      const csrf=other.filter(e=>e.tagName==='INPUT' && e.type==='hidden' && e.name==='csrfmiddlewaretoken' && !!e.value);
      const formType=other.filter(e=>e.tagName==='INPUT' && e.type==='hidden' && e.name==='form_type');
      const signupTypeOk=kind==='signup' ? formType.length===1 && formType[0].value==='signup' : formType.length===0;
      const csrfOk=csrf.length===1 && signupTypeOk && other.length===(kind==='signup'?2:1);
      return {
        values_equal:a.value===expectedFirst && b.value===expectedSecond,
        named_controls_exact:namesOk && controls.includes(a) && controls.includes(b) && csrfOk,
        expected_signup_type_confirmed:signupTypeOk,
        same_form:a.form===form && b.form===form && field.form===form,
        submit_button:button.tagName==='BUTTON' && button.type==='submit' && !button.disabled,
        action:effectiveAction, method:effectiveMethod, target:effectiveTarget||'',
        form_target:form.target||'', button_target:button.formTarget||'',
        base_target:base ? (base.getAttribute('target')||'') : '',
        native_validation:!form.noValidate && !button.formNoValidate,
        first_type:a.type, second_type:b.type,
        first_valid:a.willValidate && a.validity.valid,
        second_valid:b.willValidate && b.validity.valid,
        field_valid:field.willValidate && field.validity.valid,
        field_will_validate:field.willValidate,
        missing:field.validity.valueMissing, mismatch:field.validity.typeMismatch,
        invalid_count:invalid.length, only_field_invalid:invalid.length===1 && invalid[0]===field
      };
    """,first,second,button,field,expected_first,expected_second,kind)


def verify_native_form(evidence,case,kind):
    """Refuse uncertain browser-native submit/validation before any click."""
    try:
        url=urlparse(evidence.get("action",""))
        target_ok=all(evidence.get(k) in {"","_self"} for k in ("target","form_target","button_target","base_target"))
        base_ok=(evidence.get("values_equal") is True and evidence.get("named_controls_exact") is True
                 and evidence.get("expected_signup_type_confirmed") is True
                 and evidence.get("same_form") is True and evidence.get("submit_button") is True
                 and evidence.get("native_validation") is True and target_ok
                 and str(evidence.get("method","")).casefold()=="post"
                 and url.scheme=="https" and url.hostname=="automationexercise.com"
                 and url.port in {None,443} and not url.username and not url.password
                 and url.path==("/login" if kind=="login" else "/signup") and not url.query and not url.fragment
                 and evidence.get("first_type")==("email" if kind=="login" else "text")
                 and evidence.get("second_type")==("password" if kind=="login" else "email"))
        if not base_ok:
            return False
        if case=="UI-010":
            return (kind=="login" and evidence.get("first_valid") is True
                    and evidence.get("second_valid") is True and evidence.get("invalid_count")==0)
        expected_reason={"UI-011":"missing","UI-012":"missing","UI-013":"mismatch","UI-014":"missing","UI-015":"mismatch"}.get(case)
        first_invalid=case in {"UI-012","UI-013","UI-014"}
        return (expected_reason is not None and evidence.get("field_will_validate") is True
                and evidence.get("field_valid") is False
                and evidence.get("first_valid") is (not first_invalid)
                and evidence.get("second_valid") is first_invalid
                and evidence.get("only_field_invalid") is True and evidence.get("invalid_count")==1
                and evidence.get(expected_reason) is True
                and evidence.get("mismatch" if expected_reason=="missing" else "missing") is False)
    except (ValueError,TypeError,AttributeError):
        return False


def submit_negative_once(page,case):
    driver=page.driver
    approval=getattr(driver,"qa_consent_approval",None)
    if (getattr(driver,"qa_negative_authorized",False) is not True
            or not isinstance(approval,QAConsentApproval) or approval.batch or approval.admissions!=1
            or getattr(driver,"qa_negative_submitted",False)
            or getattr(driver,"qa_consent_blocked",False) or getattr(driver,"qa_navigation_halted",False)):
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: no fresh independently authorized case admission")
    inputs=negative_fields(case)
    print("NEGATIVE_AUTH_STAGE: before-fill")
    _anonymous_surface(page,"before-fill")
    if inputs.kind=="login":
        first_sel,second_sel,button_sel="[data-qa='login-email']","[data-qa='login-password']","[data-qa='login-button']"
        page.fill(first_sel,inputs.email).fill(second_sel,inputs.value)
    else:
        first_sel,second_sel,button_sel="[data-qa='signup-name']","[data-qa='signup-email']","[data-qa='signup-button']"
        page.fill(first_sel,inputs.value).fill(second_sel,inputs.email)
    first,second,button=(page.visible(s) for s in (first_sel,second_sel,button_sel))
    field=first if case in {"UI-010","UI-012","UI-013","UI-014"} else second
    expected_first,expected_second=(inputs.email,inputs.value) if inputs.kind=="login" else (inputs.value,inputs.email)
    try:
        evidence=native_form_evidence(page,first,second,button,field,expected_first,expected_second,inputs.kind)
        if not verify_native_form(evidence,case,inputs.kind) or not button.is_displayed() or not button.is_enabled():
            raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: native form/action/validity not uniquely confirmed; no submit")
        pace()
        _anonymous_surface(page,"before-click")
        evidence=native_form_evidence(page,first,second,button,field,expected_first,expected_second,inputs.kind)
        if not verify_native_form(evidence,case,inputs.kind) or not button.is_displayed() or not button.is_enabled():
            raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: native form changed before action; no submit")
        driver.qa_negative_submitted=True  # One click, even if its outcome is uncertain.
        print("NEGATIVE_AUTH_STAGE: click-about-to-dispatch")
        button.click()
        print("NEGATIVE_AUTH_STAGE: native-click-returned")
    except WebDriverException:
        driver.qa_navigation_halted=True
        raise NegativeAuthBlocked("NEGATIVE_AUTH_BLOCKED: native action uncertain; no retry") from None
    _anonymous_surface(page,"after-click")
    print("NEGATIVE_AUTH: one native synthetic form action; anonymous surface rechecked")
    return page


def negative_field_invalid(page,selector):
    """Observe post-click native validity without dispatching checkValidity events."""
    element=page.visible(selector)
    return page.driver.execute_script("return arguments[0].validity.valid === false",element) is True
