"""Own UI lifecycle safety using local API/page/record doubles only."""
from types import SimpleNamespace
import pytest
from api.client import ApiResult,ApiUnavailable
from support.accounts import Account
from support.owned_ui import OwnedUISession,OwnedUIBlocked,OWN_UI_GROUPS,OWN_UI_ALL_GROUPS,pre_record_anonymous_ready

pytestmark=pytest.mark.offline


class Record:
    retired=0
    def confirm_cleaned(self):self.retired+=1


class Client:
    def __init__(self,account,responses=None):
        self.account=account;self.calls=[];self.halted=False;self.closed=False
        self.responses=list(responses or [])
    def call(self,method,endpoint,**kwargs):
        self.calls.append((method,endpoint))
        if self.responses:
            code,payload=self.responses.pop(0)
            if code=="halt":self.halted=True;raise ApiUnavailable("test double")
            return ApiResult(200,{"responseCode":code,**payload},0)
        code=201 if endpoint.endswith("createAccount") else 200 if endpoint.endswith("deleteAccount") else 404
        return ApiResult(200,{"responseCode":code},0)
    def close(self):self.closed=True


class Page:
    def __init__(self,account):
        self.account=account;self.logged=False;self.driver=SimpleNamespace(current_url="https://automationexercise.com/",find_elements=self._markers)
        self.ids=[];self.removed=[];self.opened=0
    def _markers(self,_by,selector):
        if selector==".shop-menu a[href='/login']" and not self.logged:
            return [SimpleNamespace(is_displayed=lambda:True,text=self.text(selector))]
        if selector==".shop-menu a:has(b) b" and self.logged:
            return [SimpleNamespace(is_displayed=lambda:True,text=self.text(selector))]
        if selector==".shop-menu a[href='/logout']" and self.logged:
            return [SimpleNamespace(is_displayed=lambda:True,text="Logout")]
        return []
    def css(self,s):return ("css selector",s)
    def assert_origin(self):pass
    def require_clear_consent(self):pass
    def exists(self,_):return self.logged
    def text(self,selector):return "Signup / Login" if "/login" in selector else self.account.name
    def logout(self):self.logged=False;self.driver.current_url="https://automationexercise.com/login";return self
    def open(self):self.opened+=1;self.driver.current_url="https://automationexercise.com/view_cart";return self
    def items(self):return [SimpleNamespace(id_=i,quantity=2) for i in self.ids]
    def visible(self,selector):return SimpleNamespace(is_displayed=lambda:not self.ids or "/login" in selector)
    def remove(self,item):self.removed.append(item);self.ids.remove(item)


def setup(monkeypatch,case,responses):
    monkeypatch.setattr("support.owned_ui.pace",lambda:None)
    account=Account.fresh()
    nodes=[n for group in OWN_UI_ALL_GROUPS.values() for n in group]
    node=next(n for n in nodes if f"ui_{case:03d}" in n)
    record=Record()
    payload={"user":{"email":account.email,"name":account.name}}
    responses=[(code,payload if value=="own" else value) for code,value in responses]
    if 60<=case<=65 and responses and responses[0][0]==201:
        responses[1:1]=[(200,{}),(200,payload)]
    client=Client(account,responses)
    owner=OwnedUISession(node,account,record,client,policy_only=True)
    # This double does not emulate WebDriver; actual browser fence separately tested.
    monkeypatch.setattr(owner,"_browser_boundary",lambda _:None)
    page=Page(account)
    original_logout=page.logout
    def logout():
        owner.guard_click(".shop-menu a[href='/logout']");return original_logout()
    page.logout=logout
    return owner,page,record,client


def confirmed_identity(s,p):
    if s.case==60:
        s.login_attempted=True;p.logged=True;p.driver.current_url="https://automationexercise.com/"
    elif s.case==61:
        s.login_attempted=True;s.logout_attempted=True;s.logout_confirmed=True;p.logged=False;p.driver.current_url="https://automationexercise.com/login"
    elif s.case==62:
        s.login_attempted=True;p.logged=False;p.driver.current_url="https://automationexercise.com/login"
    elif s.case==63:
        s.signup_attempted=True;p.logged=False;p.driver.current_url="https://automationexercise.com/signup"
    else:
        p.driver.current_url="https://automationexercise.com/login"
        return
    s.confirm_identity_post(p)

def test_exact_eight_owned_ui_nodes():
    nodes=[n for group in OWN_UI_ALL_GROUPS.values() for n in group]
    assert len(set(nodes))==len(nodes)==8 and [len(g) for g in OWN_UI_ALL_GROUPS.values()]==[1,4,2,1]
    assert OWN_UI_GROUPS=={}


def test_api_created_account_delete_and_two_404_before_retirement(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[(201,{}),(200,{}),(200,"own"),(200,{}),(404,{}),(404,{})])
    s.prepare(p);assert s.creation_confirmed and r.retired==0
    confirmed_identity(s,p)
    s.finish(p,p,p)
    assert c.calls==[("POST","/api/createAccount"),("POST","/api/verifyLogin"),("GET","/api/getUserDetailByEmail"),("POST","/api/verifyLogin"),("GET","/api/getUserDetailByEmail"),("DELETE","/api/deleteAccount"),("POST","/api/verifyLogin"),("GET","/api/getUserDetailByEmail")]
    assert r.retired==1 and not s.pending and c.closed and not p.logged


def test_creation_uncertain_circuit_no_further_request(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[("halt",{})])
    with pytest.raises(ApiUnavailable):s.prepare(p)
    with pytest.raises(OwnedUIBlocked):s.finish(p,p,p)
    assert len(c.calls)==1 and r.retired==0 and s.pending and c.closed


def test_wrong_owner_never_delete(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[(201,{}),(200,{}),(200,{"user":{"email":"unknown@example.invalid","name":"unknown"}})])
    s.prepare(p);confirmed_identity(s,p)
    with pytest.raises(OwnedUIBlocked):s.finish(p,p,p)
    assert not any(m=="DELETE" for m,e in c.calls) and r.retired==0


def test_delete_readback_incomplete_retains_record(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[(201,{}),(200,{}),(200,"own"),(200,{}),(200,{})])
    s.prepare(p);confirmed_identity(s,p)
    with pytest.raises(AssertionError):s.finish(p,p,p)
    assert r.retired==0 and s.delete_attempted and s.pending


def test_signup_first_stage_only_verified_absent(monkeypatch):
    s,p,r,c=setup(monkeypatch,59,[(404,{}),(404,{})])
    s.prepare(p);s.guard_click("[data-qa='signup-button']")
    s.registration_surface_confirmed=True
    monkeypatch.setattr(s,"_registration_postcheck",lambda _:None)
    s.finish(p,p,p)
    assert c.calls==[("POST","/api/verifyLogin"),("GET","/api/getUserDetailByEmail")] and r.retired==1


def test_ui_signup_delete_own_verified_before_retire(monkeypatch):
    s,p,r,c=setup(monkeypatch,66,[(200,{}),(200,"own"),(404,{}),(404,{})])
    s.prepare(p);s.guard_click("[data-qa='signup-button']");s.guard_click("[data-qa='create-account']")
    s.confirm_ui_creation(p.driver);s.guard_click(".shop-menu a[href='/delete_account']")
    s.confirm_ui_deletion_response();s.finish(p,p,p)
    assert not any(m=="DELETE" for m,e in c.calls) and r.retired==1


def test_uncertain_ui_delete_never_retry(monkeypatch):
    s,p,r,c=setup(monkeypatch,66,[(200,{}),(200,"own")])
    s.prepare(p);s.guard_click("[data-qa='signup-button']");s.guard_click("[data-qa='create-account']")
    s.confirm_ui_creation(p.driver);s.guard_click(".shop-menu a[href='/delete_account']")
    with pytest.raises(OwnedUIBlocked):s.finish(p,p,p)
    assert len(c.calls)==2 and r.retired==0


@pytest.mark.parametrize("selector",["a[href='/payment']","[data-qa='create-account']",".contact-form input"])
def test_checkout_owned_cannot_click_unreviewed_order_or_create(monkeypatch,selector):
    s,p,r,c=setup(monkeypatch,65,[])
    with pytest.raises(OwnedUIBlocked):s.guard_click(selector)


def test_wrong_email_rejected_before_send(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[])
    with pytest.raises(OwnedUIBlocked):s.guard_fill("[data-qa='login-email']","other@example.invalid")


def test_owned_cart_preflight_and_cleanup_exact_product(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[(201,{}),(200,{}),(200,"own"),(200,{}),(404,{}),(404,{})])
    s.prepare(p);p.logged=True;s.prepare_owned_cart(p,p)
    s.guard_click(".product-information .cart")
    s.register_cart_add("https://automationexercise.com/product_details/1");p.ids=[1]
    p.driver.current_url="https://automationexercise.com/view_cart";s.confirm_owned_view_cart(p)
    s.guard_cart_proceed(p.items())
    s.finish(p,p,p)
    assert p.removed==[1] and s.own_cart_cleaned and r.retired==1


def test_unknown_owned_cart_line_never_delete_or_remove(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[(201,{})])
    s.prepare(p);p.logged=True;s.prepare_owned_cart(p,p)
    s.guard_click(".product-information .cart");s.register_cart_add("https://automationexercise.com/product_details/1")
    p.ids=[1,9]
    p.driver.current_url="https://automationexercise.com/view_cart";s.confirm_owned_view_cart(p)
    with pytest.raises(OwnedUIBlocked):s.finish(p,p,p)
    assert not p.removed and r.retired==0 and not any(m=="DELETE" for m,e in c.calls)


def test_final_ui_and_api_mutation_scopes_both_retired(pytestconfig):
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
        def getoption(self,name):return {"--live":True,"--allow-write":True,"--allow-qa-consent":False,"--max-live-cases":8}.get(name,False)
    class Item:
        nodeid="test"
        def __init__(self,markers):self.markers=markers;self.applied=[]
        def get_closest_marker(self,name):return name in self.markers
        def add_marker(self,mark):self.applied.append(mark)
    ui=Item({"live","write","ui"});api=Item({"live","write","api"})
    pytest_collection_modifyitems(Config(),[ui,api])
    assert len(ui.applied)==1 and ui.applied[0].name=="skip" and len(api.applied)==1 and api.applied[0].name=="skip"


def test_budget_overflow_holds_without_seventh_request_or_retirement(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[(201,{})])
    s.prepare(p);confirmed_identity(s,p)
    s.api_attempts=8
    with pytest.raises(OwnedUIBlocked,match="budget"):
        s.finish(p,p,p)
    assert len(c.calls)==3 and r.retired==0 and s.pending and c.closed


def test_absence_detail_unconfirmed_after_login404_retains(monkeypatch):
    s,p,r,c=setup(monkeypatch,59,[(404,{}),(400,{})])
    s.prepare(p);s.guard_click("[data-qa='signup-button']")
    s.registration_surface_confirmed=True
    monkeypatch.setattr(s,"_registration_postcheck",lambda _:None)
    with pytest.raises(AssertionError):
        s.finish(p,p,p)
    assert len(c.calls)==2 and r.retired==0 and s.pending


def test_budget_exact_by_case_group_from_lifecycle_paths(monkeypatch):
    # 059: verify two absent; 066: verify identity two + absence two;
    # all API-created UI cases: create + verify identity two + delete + absence two.
    for case in range(60,66):
        s,p,r,c=setup(monkeypatch,case,[(201,{}),(200,{}),(200,"own"),(200,{}),(404,{}),(404,{})])
        s.prepare(p);confirmed_identity(s,p);s.finish(p,p,p)
        assert s.api_attempts==8 and len(c.calls)==8 and r.retired==1

def test_exact_owned_name_not_substring(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[]);p.logged=True
    p.text=lambda _:p.account.name+" other"
    with pytest.raises(OwnedUIBlocked,match="not uniquely confirmed"):s.assert_owned_login_ui(p)


def test_positive_anonymous_header_required(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[]);p.text=lambda _:"Unknown"
    with pytest.raises(OwnedUIBlocked,match="anonymous header"):s.prepare(p)
    assert not c.calls


def test_browser_boundary_rechecked_after_pacing_before_api(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[])
    states=[]
    monkeypatch.setattr(s,"_browser_boundary",lambda _:states.append("check"))
    monkeypatch.setattr("support.owned_ui.pace",lambda:setattr(p.driver,"qa_navigation_halted",True))
    with pytest.raises(OwnedUIBlocked):s.prepare(p)
    assert not c.calls and s.pending and len(states)>=1


def test_exact_browser_profile_guard_rejects_missing_approval(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[])
    with pytest.raises(OwnedUIBlocked,match="browser boundary"):OwnedUISession._browser_boundary(s,p.driver)
    assert not c.calls


@pytest.mark.parametrize("href",["https://automationexercise.com/payment","https://example.invalid/checkout","https://automationexercise.com/checkout?x=1"])
def test_owned_native_checkout_anchor_exact(monkeypatch,href):
    s,p,r,c=setup(monkeypatch,65,[])
    p.driver.current_url="https://automationexercise.com/view_cart"
    p.driver.execute_script=lambda *_:dict(anchor=True,href=href,target="",base="",unique=True,associated=True,actionable=True,no_form=True,no_inline=True)
    with pytest.raises(OwnedUIBlocked,match="native link"):s._exact_anchor(p,object(),"/checkout")


def test_owned_registration_selectors_match_actual_pom(monkeypatch):
    s,p,r,c=setup(monkeypatch,66,[])
    for selector,field in (("first_name","firstname"),("last_name","lastname"),("address","address1")):
        s.guard_fill(f"[data-qa='{selector}']",getattr(s.account,field))
    with pytest.raises(OwnedUIBlocked):s.guard_fill("[data-qa='first_name']","someone else")


def test_owned_all_rows_must_be_unique_owned(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    with pytest.raises(OwnedUIBlocked):s.validate_rows([SimpleNamespace(id_=1)])


def test_own_creation_form_blocked_without_verified_native_evidence(monkeypatch):
    s,p,r,c=setup(monkeypatch,66,[])
    p.driver.current_url="https://automationexercise.com/signup"
    p.driver.execute_script=lambda *_:dict(valid=False)
    with pytest.raises(OwnedUIBlocked,match="create form"):s._verify_create(p,object())
    assert not c.calls and r.retired==0

def test_outstanding_recovery_prevents_new_session_without_reading(tmp_path):
    from support.owned_ui import require_no_pending_recovery
    from support.recovery import RecoveryUnavailable
    parent=tmp_path/"reports"
    require_no_pending_recovery(parent)
    private=parent/"private-recovery";private.mkdir()
    require_no_pending_recovery(parent)
    record=private/"unresolved"
    record.write_text("test sentinel")
    with pytest.raises(RecoveryUnavailable,match="Prior recovery"):require_no_pending_recovery(parent)
    assert record.read_text()=="test sentinel"


def test_owned_native_viewcart_requires_actual_modal_association(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    p.logged=True
    p.driver.execute_script=lambda *_:{"associated":False}
    with pytest.raises(OwnedUIBlocked,match="modal association"):s.before_click(p,"#cartModal a[href='/view_cart']",object())
    assert not c.calls


def test_registration_metadata_probe_only_reads_public_native_structure(monkeypatch,capsys):
    s,p,r,c=setup(monkeypatch,59,[])
    p.driver.current_url="https://automationexercise.com/signup"
    scripts=[]
    def execute(script,*args):
        scripts.append(script)
        return {"associated":True,"exact_signup_action":True,"controls":[]}
    p.driver.execute_script=execute
    monkeypatch.setattr(s,"_registration_postcheck",lambda _:object())
    s.observe_registration_surface(p)
    assert len(scripts)==1 and ".value" not in scripts[0] and ".submit(" not in scripts[0] and ".click(" not in scripts[0]
    assert "OWN_REGISTRATION_SURFACE" in capsys.readouterr().out
    assert not c.calls and not s.creation_attempted


@pytest.mark.parametrize("case,kind",[(59,"signup"),(60,"login")])
def test_integrated_v17_native_auth_contract_accepts_only_exact_own_values(monkeypatch,case,kind):
    s,p,r,c=setup(monkeypatch,case,[]);p.driver.current_url="https://automationexercise.com/login"
    marker=[]
    ev={"values_equal":True,"named_controls_exact":True,"expected_signup_type_confirmed":True,
        "same_form":True,"submit_button":True,"native_validation":True,
        "action":"https://automationexercise.com/"+kind,"method":"post",
        "target":"","form_target":"","button_target":"","base_target":"",
        "first_type":"email" if kind=="login" else "text","second_type":"password" if kind=="login" else "email",
        "first_valid":True,"second_valid":True,"invalid_count":0}
    def observed(page,first,second,button,field,a,b,k):
        marker.append((a,b,k))
        return ev
    monkeypatch.setattr("support.owned_ui.native_form_evidence",observed)
    monkeypatch.setattr(s,"_unique_native_auth",lambda *_:None)
    selector="[data-qa='login-button']" if kind=="login" else "[data-qa='signup-button']"
    s._valid_owned_form(p,selector,object())
    assert marker==[(s.account.email,s.account.password,kind)] if kind=="login" else marker==[(s.account.name,s.account.email,kind)]
    ev["expected_signup_type_confirmed"]=False
    with pytest.raises(OwnedUIBlocked,match="not verified"):s._valid_owned_form(p,selector,object())
    assert not c.calls


@pytest.mark.parametrize("route",["/delete_account","/logout","/checkout","/signup","/account_created","/account_deleted"])
def test_direct_navigation_cannot_trigger_owned_effectful_route(monkeypatch,route):
    s,p,r,c=setup(monkeypatch,66,[])
    with pytest.raises(OwnedUIBlocked,match="direct navigation"):s.guard_navigation(route)
    assert not c.calls and not s.delete_attempted


def test_owned_wrong_actual_quantity_holds_without_remove(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    s.own_cart_attempted=True
    with pytest.raises(OwnedUIBlocked,match="quantity"):s.validate_rows([SimpleNamespace(id_=1,quantity=3)])
    assert s.pending and not c.calls


def test_owned_duplicate_login_marker_cannot_prove_identity(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[]);p.logged=True
    original=p.driver.find_elements
    p.driver.find_elements=lambda b,sel:original(b,sel)*2 if sel==".shop-menu a:has(b) b" else original(b,sel)
    with pytest.raises(OwnedUIBlocked,match="uniquely confirmed"):s.assert_owned_login_ui(p)


@pytest.mark.parametrize("suffix",["?x=1","#google_vignette"])
def test_owned_native_auth_exact_route_rejects_params(monkeypatch,suffix):
    s,p,r,c=setup(monkeypatch,59,[])
    p.driver.current_url="https://automationexercise.com/login"+suffix
    with pytest.raises(OwnedUIBlocked,match="exact authentication route"):
        s._valid_owned_form(p,"[data-qa='signup-button']",object())
    assert not c.calls

def test_owned_native_auth_rejects_ambiguous_controls(monkeypatch):
    s,p,r,c=setup(monkeypatch,59,[])
    p.driver.current_url="https://automationexercise.com/login"
    p.driver.execute_script=lambda *_:False
    with pytest.raises(OwnedUIBlocked,match="unique native"):
        s._valid_owned_form(p,"[data-qa='signup-button']",object())
    assert not c.calls

def test_059_early_failure_retains_record_without_api(monkeypatch):
    s,p,r,c=setup(monkeypatch,59,[])
    s.prepare(p);s.guard_click("[data-qa='signup-button']")
    with pytest.raises(OwnedUIBlocked,match="postcondition"):
        s.finish(p,p,p)
    assert r.retired==0 and not c.calls and s.pending

def test_059_unverified_after_absence_retains(monkeypatch):
    s,p,r,c=setup(monkeypatch,59,[(404,{}),(404,{})])
    s.prepare(p);s.guard_click("[data-qa='signup-button']");s.registration_surface_confirmed=True
    calls=[]
    def check(_):
        calls.append(1)
        if len(calls)==2:s.stop("postcondition changed")
    monkeypatch.setattr(s,"_registration_postcheck",check)
    with pytest.raises(OwnedUIBlocked,match="changed"):s.finish(p,p,p)
    assert len(c.calls)==2 and r.retired==0 and s.pending


def test_api_created_identity_mismatch_before_browser_effect(monkeypatch):
    s,p,r,c=setup(monkeypatch,60,[(201,{})])
    c.responses[2]=(200,{"user":{"email":"unknown@example.invalid","name":"unknown"}})
    with pytest.raises(OwnedUIBlocked,match="identity verification"):
        s.prepare(p)
    assert not s.creation_confirmed and len(c.calls)==3 and r.retired==0

@pytest.mark.parametrize("flag",["unique","associated","actionable","no_form","no_inline"])
def test_owned_native_anchor_uncertainty_holds(monkeypatch,flag):
    s,p,r,c=setup(monkeypatch,61,[]);p.driver.current_url="https://automationexercise.com/"
    ev=dict(anchor=True,href="https://automationexercise.com/logout",target="",base="",unique=True,associated=True,actionable=True,no_form=True,no_inline=True)
    ev[flag]=False;p.driver.execute_script=lambda *_:ev
    with pytest.raises(OwnedUIBlocked,match="native link"):
        s._exact_anchor(p,object(),"/logout")

def test_logout_second_attempt_rejected(monkeypatch):
    s,p,r,c=setup(monkeypatch,61,[])
    s.guard_click(".shop-menu a[href='/logout']")
    with pytest.raises(OwnedUIBlocked,match="second UI logout"):s.guard_click(".shop-menu a[href='/logout']")


@pytest.mark.parametrize("case",[60,61,62,63])
def test_identity_unconfirmed_postcondition_retains_before_cleanup(monkeypatch,case):
    s,p,r,c=setup(monkeypatch,case,[(201,{})]);s.prepare(p)
    with pytest.raises(OwnedUIBlocked,match="postcondition unconfirmed"):s.finish(p,p,p)
    assert len(c.calls)==3 and r.retired==0 and s.pending and not s.delete_attempted

def test_negative_unexpected_owned_login_retains_no_logout_delete(monkeypatch):
    s,p,r,c=setup(monkeypatch,62,[(201,{})]);s.prepare(p);confirmed_identity(s,p);p.logged=True
    with pytest.raises(OwnedUIBlocked):s.finish(p,p,p)
    assert len(c.calls)==3 and not s.logout_attempted and not s.delete_attempted and s.pending

def test_duplicate_registration_unexpected_create_marker_retains(monkeypatch):
    s,p,r,c=setup(monkeypatch,63,[(201,{})]);s.prepare(p);confirmed_identity(s,p)
    p.exists=lambda sel:sel=="[data-qa='create-account']"
    with pytest.raises(OwnedUIBlocked,match="unexpected account"):s.finish(p,p,p)
    assert len(c.calls)==3 and s.pending


def test_pre_record_positive_wait_requires_unique_visible_anon_header(monkeypatch):
    s,p,r,c=setup(monkeypatch,62,[])
    marker=SimpleNamespace(is_displayed=lambda:True,text="Signup / Login")
    observations=[[],[marker,marker],[marker]]
    p.driver.find_elements=lambda _b,selector:observations.pop(0) if selector==".shop-menu a[href='/login']" else []
    def until(check):
        assert check(p.driver) is False
        assert check(p.driver) is False
        assert check(p.driver) is True
    p.wait=SimpleNamespace(until=until)
    pre_record_anonymous_ready(p)
    assert not c.calls and r.retired==0

def test_pre_record_unexpected_state_stops_before_record(monkeypatch):
    s,p,r,c=setup(monkeypatch,62,[])
    p.logged=True
    p.wait=SimpleNamespace(until=lambda check:check(p.driver))
    with pytest.raises(OwnedUIBlocked,match="unexpected account surface"):pre_record_anonymous_ready(p)
    assert not c.calls

def test_pre_record_timeout_withholds_mutation(monkeypatch):
    from selenium.common.exceptions import TimeoutException
    s,p,r,c=setup(monkeypatch,62,[])
    def until(check):raise TimeoutException("synthetic")
    p.wait=SimpleNamespace(until=until)
    with pytest.raises(OwnedUIBlocked,match="before record"):pre_record_anonymous_ready(p)
    assert not c.calls

def test_pre_record_wrong_route_holds(monkeypatch):
    s,p,r,c=setup(monkeypatch,62,[])
    p.driver.current_url="https://automationexercise.com/#google_vignette"
    p.wait=SimpleNamespace(until=lambda check:check(p.driver))
    with pytest.raises(OwnedUIBlocked,match="root route"):pre_record_anonymous_ready(p)
    assert not c.calls
def test_owned_cart_add_rejects_vignette_before_mutation(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[]);s.cart_prepared=True
    with pytest.raises(OwnedUIBlocked,match="cart add outside"):
        s.register_cart_add("https://automationexercise.com/product_details/1#google_vignette")
    assert not s.own_cart_attempted

def test_owned_cart_cannot_proceed_without_verified_modal(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[]);s.cart_prepared=True
    s.register_cart_add("https://automationexercise.com/product_details/1")
    with pytest.raises(OwnedUIBlocked,match="checkout review"):
        s.guard_cart_proceed([SimpleNamespace(id_=1,quantity=2)])

def test_owned_unknown_checkout_destination_preserves_scope(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[]);p.driver.current_url="https://automationexercise.com/view_cart";p.logged=True
    ev=dict(anchor=True,href="https://automationexercise.com/view_cart",target="",base="",unique=True,associated=True,actionable=True,no_form=True,no_inline=True)
    p.driver.execute_script=lambda *_:ev
    with pytest.raises(OwnedUIBlocked,match="native link"):
        s._exact_anchor(p,object(),"/checkout")
    assert not s.own_checkout_attempted and s.pending


def test_checkout_pre_effect_refusal_exact_cleanup_only(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[(201,{}),(200,{}),(200,"own"),(200,{}),(404,{}),(404,{})])
    s.prepare(p);p.logged=True;s.prepare_owned_cart(p,p)
    s.register_cart_add("https://automationexercise.com/product_details/1")
    p.ids=[1];p.driver.current_url="https://automationexercise.com/view_cart";s.confirm_owned_view_cart(p)
    with pytest.raises(OwnedUIBlocked,match="no checkout dispatched"):
        s.refuse_checkout_before_dispatch(p,p.items())
    assert s.own_checkout_refused and not s.own_checkout_attempted and not s.blocked
    s.finish(p,p,p)
    assert p.removed==[1] and s.own_cart_cleaned and r.retired==1 and len(c.calls)==8

def test_checkout_refusal_after_dispatch_never_frees_resources(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    s.own_checkout_attempted=True;s.creation_confirmed=True
    p.logged=True;p.driver.current_url="https://automationexercise.com/view_cart"
    with pytest.raises(OwnedUIBlocked,match="uncertain checkout"):s.refuse_checkout_before_dispatch(p,[])
    assert s.blocked and s.pending and not c.calls

def test_checkout_refusal_unknown_row_never_removes(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    s.creation_confirmed=True;s.own_cart_attempted=True
    p.logged=True;p.driver.current_url="https://automationexercise.com/view_cart"
    with pytest.raises(OwnedUIBlocked,match="checkout review"):
        s.refuse_checkout_before_dispatch(p,[SimpleNamespace(id_=9,quantity=2)])
    assert s.blocked and not s.own_checkout_refused and not c.calls


def test_owned_cart_preflight_redirect_withholds(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    p.logged=True
    p.open=lambda:setattr(p.driver,"current_url","https://automationexercise.com/view_cart#google_vignette")
    with pytest.raises(OwnedUIBlocked,match="exact authentication route"):
        s.prepare_owned_cart(p,p)
    assert not s.cart_prepared and not s.own_cart_attempted and not c.calls

@pytest.mark.parametrize("stage",["open","remove","header_after_remove"])
def test_cleanup_unknown_route_or_header_never_deletes_identity(monkeypatch,stage):
    s,p,r,c=setup(monkeypatch,64,[(201,{})])
    s.prepare(p);p.logged=True;s.prepare_owned_cart(p,p)
    s.register_cart_add("https://automationexercise.com/product_details/1")
    p.ids=[1];p.driver.current_url="https://automationexercise.com/view_cart";s.confirm_owned_view_cart(p)
    if stage=="open":
        p.open=lambda:setattr(p.driver,"current_url","https://automationexercise.com/view_cart#google_vignette")
    elif stage=="remove":
        original=p.remove
        def redirected(item):
            original(item);p.driver.current_url="https://automationexercise.com/"
        p.remove=redirected
    else:
        original=p.remove
        def lost_header(item):
            original(item);p.logged=False
        p.remove=lost_header
    with pytest.raises(OwnedUIBlocked):s.finish(p,p,p)
    assert not s.own_cart_cleaned and not s.logout_attempted and not s.delete_attempted and s.pending and len(c.calls)==3

def test_logout_native_exact_cart_source_requires_clean_latch(monkeypatch):
    s,p,r,c=setup(monkeypatch,64,[])
    p.driver.current_url="https://automationexercise.com/view_cart";p.logged=True
    ev=dict(anchor=True,href="https://automationexercise.com/logout",target="",base="",unique=True,associated=True,actionable=True,no_form=True,no_inline=True)
    p.driver.execute_script=lambda *_:ev
    with pytest.raises(OwnedUIBlocked,match="native link source"):
        s._exact_anchor(p,object(),"/logout")
    s,p,r,c=setup(monkeypatch,64,[])
    p.driver.current_url="https://automationexercise.com/view_cart";p.logged=True;s.own_cart_cleaned=True
    p.driver.execute_script=lambda *_:ev
    assert s._exact_anchor(p,object(),"/logout") is True
