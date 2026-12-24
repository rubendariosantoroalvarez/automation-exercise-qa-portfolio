"""Guest cart ownership/cleanup profile policy with local doubles only."""
from types import SimpleNamespace
import pytest
from support.guest_cart import GUEST_CART_GROUPS,GUEST_CART_ALL_GROUPS,GuestCartSession,GuestCartBlocked

pytestmark=pytest.mark.offline


def state(case):
    node=next(n for group in GUEST_CART_ALL_GROUPS.values() for n in group if f"UI-{case:03d}" in n or f"ui_{case:03d}" in n)
    return GuestCartSession.from_node(node,policy_only=True)


class Cart:
    def __init__(self,ids=(),anonymous=True):
        self.ids=list(ids);self.quantities={};self.anonymous=anonymous;self.opened=0;self.removed=[];self.driver=SimpleNamespace(find_elements=lambda *_:[SimpleNamespace(is_displayed=lambda:self.anonymous,text=" Signup / Login")])
        self.stuck=False
    def open(self):self.opened+=1;return self
    def assert_origin(self):pass
    def exists(self,_):return not self.anonymous
    def require_clear_consent(self):pass
    def css(self,s):return ("css selector",s)
    def items(self):return [SimpleNamespace(id_=i,quantity=self.quantities.get(i,1)) for i in self.ids]
    def visible(self,_):return SimpleNamespace(is_displayed=lambda:not self.ids and not self.stuck)
    def remove(self,item):
        self.removed.append(item)
        if not self.stuck:self.ids.remove(item)


def setup_guest(case=51):
    s=state(case);cart=Cart();s.prepare(cart);return s,cart


def add(s,i):
    from support.guest_cart import ADD_SEQUENCE
    s.guard_click(".product-information .cart")
    s.register_add(f"https://automationexercise.com/product_details/{i}",ADD_SEQUENCE[s.case][s.adds][1])
    s.armed_id=None


def test_exact_groups_and_ids():
    nodes=[n for group in GUEST_CART_ALL_GROUPS.values() for n in group]
    assert len(nodes)==len(set(nodes))==12
    assert GUEST_CART_GROUPS=={}
    assert {GuestCartSession.from_node(n,policy_only=True).case for n in nodes}==set(range(47,59))
    active={n for group in GUEST_CART_GROUPS.values() for n in group}
    assert {GuestCartSession.from_node(n).case for n in active}==set()
    for node in set(nodes)-active:
        with pytest.raises(GuestCartBlocked):GuestCartSession.from_node(node)


@pytest.mark.parametrize("ids,anonymous", [([9],True),([],False)])
def test_preflight_holds_unknown_or_authenticated_without_removal(ids,anonymous):
    s=state(47);cart=Cart(ids,anonymous)
    with pytest.raises(GuestCartBlocked):s.prepare(cart)
    assert not cart.removed and not s.attempted_ids


def test_registered_products_removed_and_empty_verified():
    s,c=setup_guest();add(s,1);s.confirm_modal_transition("close","https://automationexercise.com/product_details/1");add(s,2);c.ids=[1,2];c.quantities={1:1,2:2}
    assert s.pending
    s.finish(c)
    assert c.removed==[1,2] and s.cleanup_confirmed and not s.pending


def test_unknown_line_holds_before_any_removal():
    s,c=setup_guest();add(s,1);c.ids=[1,9]
    with pytest.raises(GuestCartBlocked):s.finish(c)
    assert c.removed==[] and s.pending and s.blocked


def test_circuit_open_holds_cleanup_without_new_navigation():
    s,c=setup_guest();add(s,1);c.ids=[1];c.driver.qa_navigation_halted=True
    with pytest.raises(GuestCartBlocked):s.finish(c)
    assert c.opened==1 and not c.removed and s.pending


def test_cleanup_stuck_retains_pending():
    s,c=setup_guest();add(s,1);c.ids=[1];c.stuck=True
    with pytest.raises(GuestCartBlocked):s.finish(c)
    assert s.pending and s.blocked


@pytest.mark.parametrize("target",["/checkout","/payment","/place_order","/product_details/9","/delete_account","/login"])
def test_unapproved_guest_routes_block(target):
    s,_=setup_guest(47)
    with pytest.raises(GuestCartBlocked):s.guard_target(target)


def test_add_requires_registered_exact_case_product():
    s,_=setup_guest(47)
    with pytest.raises(GuestCartBlocked):s.verify_add_evidence({})


def test_second_add_outside_budget_no_new_id():
    s,_=setup_guest(47);add(s,1)
    with pytest.raises(GuestCartBlocked):s.register_add("https://automationexercise.com/product_details/1",1)
    assert s.adds==1 and s.attempted_ids=={1}


def test_wrong_product_registration_blocked():
    s,_=setup_guest(47)
    with pytest.raises(GuestCartBlocked):s.register_add("https://automationexercise.com/product_details/2",1)
    assert not s.attempted_ids


def test_guest_proceed_only_for_invitation_and_owned_rows():
    s,_=setup_guest(57);add(s,1)
    s.confirm_modal_transition("view_cart","https://automationexercise.com/view_cart")
    s.guard_proceed([SimpleNamespace(id_=1,quantity=1)]);s.guard_click(".check_out")
    with pytest.raises(GuestCartBlocked):s.guard_proceed([SimpleNamespace(id_=9)])


def test_guest_login_link_only_for_058_and_no_submit():
    s,_=setup_guest(58);s.guard_target("/login");s.invitation_verified=True;s.guard_click("#checkoutModal a[href='/login']")
    with pytest.raises(GuestCartBlocked):s.guard_click("[data-qa='login-button']")


def test_quantity_exact_allowed_set():
    s,_=setup_guest(50);s.guard_fill("#quantity","10")
    with pytest.raises(GuestCartBlocked):s.guard_fill("#quantity","11")


def test_payment_or_place_order_cannot_be_clicked():
    s,_=setup_guest(58)
    with pytest.raises(GuestCartBlocked):s.guard_click("a[href='/payment']")


def test_ordinary_live_collection_skips_cart_without_explicit_gate(pytestconfig):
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
        def getoption(self,name):return {"--live":True,"--allow-qa-consent":False,"--qa-guest-cart-group":None,"--max-live-cases":4}.get(name,False)
    class Item:
        nodeid="cart-case"
        def __init__(self):self.markers=[]
        def get_closest_marker(self,name):return name in {"live","stateful_cart"}
        def add_marker(self,mark):self.markers.append(mark)
    item=Item();pytest_collection_modifyitems(Config(),[item])
    assert len(item.markers)==1 and item.markers[0].name=="skip"
    assert "explicit separate QA scope" in item.markers[0].kwargs["reason"]


def valid_add(**changes):
    return dict(associated=True,button=True,no_form_submit=True,unique_quantity=True,
                unique_product=True,quantity="1",product="1") | changes


@pytest.mark.parametrize("changes",[
    dict(associated=False),dict(button=False),dict(no_form_submit=False),
    dict(unique_quantity=False),dict(unique_product=False),dict(quantity="2"),
    dict(product="2"),dict(quantity=None),dict(product="x")])
def test_native_add_mismatch_is_blocked_before_record(changes):
    s,_=setup_guest(47)
    with pytest.raises(GuestCartBlocked):s.verify_add_evidence(valid_add(**changes))
    assert not s.attempted_ids and s.adds==0


def test_native_add_sequence_exact_not_set_membership():
    s,_=setup_guest(51)
    assert s.verify_add_evidence(valid_add())==(1,1)
    add(s,1)
    s.confirm_modal_transition("close","https://automationexercise.com/product_details/1")
    assert s.verify_add_evidence(valid_add(product="2",quantity="2"))==(2,2)
    with pytest.raises(GuestCartBlocked):s.verify_add_evidence(valid_add(product="2",quantity="1"))


@pytest.mark.parametrize("changes",[
    dict(anchor=False),dict(href="/checkout"),dict(href="/payment"),
    dict(toggle=None),dict(target="#other"),dict(no_window_target=False),dict(modal_unique=False)])
def test_guest_proceed_must_be_confirmed_modal(changes):
    s,_=setup_guest(57)
    valid=dict(anchor=True,unique_candidate=True,same_element=True,cart_container=True,native_actionable=True,
               no_form_submit=True,no_inline_handler=True,href=None,toggle="modal",target="#checkoutModal",no_window_target=True,modal_unique=True)
    s.verify_proceed_evidence(valid)
    with pytest.raises(GuestCartBlocked):s.verify_proceed_evidence(valid|changes)


def test_positive_guest_marker_missing_blocks_preflight():
    s=state(47);cart=Cart()
    cart.driver.find_elements=lambda *_:[]
    with pytest.raises(GuestCartBlocked):s.prepare(cart)
    assert not s.prepared and not s.attempted_ids


@pytest.mark.parametrize("ids",[[1,1],[9],[1,9]])
def test_all_row_ownership_validation_blocks_duplicate_unknown(ids):
    s,_=setup_guest(47);add(s,1)
    with pytest.raises(GuestCartBlocked):s.validate_rows([SimpleNamespace(id_=i) for i in ids])

@pytest.mark.parametrize("row_id,visible",[("product-1",False),("unknown",True),("",True)])
def test_cart_inspects_even_hidden_or_unknown_dom_rows(row_id,visible):
    from pages.cart import Cart as RealCart
    s,_=setup_guest(47);add(s,1)
    row=SimpleNamespace(get_attribute=lambda _:row_id,is_displayed=lambda:visible)
    driver=SimpleNamespace(qa_guest_cart_session=s,find_elements=lambda *_:[row])
    p=RealCart(driver);p.require_clear_consent=lambda:None
    with pytest.raises(GuestCartBlocked,match="hidden or unrecognized"):p.items()

@pytest.mark.parametrize("changes",[
    dict(associated=False),dict(modal_unique=False),dict(anchor=False),
    dict(href="https://automationexercise.com/payment"),dict(href="https://example.invalid/view_cart"),
    dict(no_window_target=False)])
def test_view_cart_modal_effective_native_link_exact(changes):
    s,_=setup_guest(47)
    valid=dict(associated=True,modal_unique=True,unique_candidate=True,same_element=True,native_actionable=True,anchor=True,href="https://automationexercise.com/view_cart",no_window_target=True)
    s.verify_cart_modal_evidence("#cartModal a[href='/view_cart']",valid)
    with pytest.raises(GuestCartBlocked):s.verify_cart_modal_evidence("#cartModal a[href='/view_cart']",valid|changes)


@pytest.mark.parametrize("changes",[
    dict(associated=False),dict(modal_unique=False),dict(button=False),
    dict(no_form_submit=False),dict(dismiss="other")])
def test_close_cart_modal_native_dismiss_only(changes):
    s,_=setup_guest(51)
    valid=dict(associated=True,modal_unique=True,unique_candidate=True,same_element=True,native_actionable=True,
               button=True,native_type="button",type_attribute="button",type_attribute_present=True,no_form_submit=True,
               no_form_overrides=True,no_inline_handler=True,no_window_target=True,dismiss="modal",bs_dismiss=None)
    s.verify_cart_modal_evidence("#cartModal button.close-modal",valid)
    with pytest.raises(GuestCartBlocked):s.verify_cart_modal_evidence("#cartModal button.close-modal",valid|changes)


@pytest.mark.parametrize("case,qty",[(53,1),(55,2),(57,1),(58,1)])
def test_active_single_exact_attempt_quantity_or_empty(case,qty):
    s,_=setup_guest(case);add(s,1)
    assert s.attempted_quantities=={1:qty}
    s.validate_rows([])
    s.validate_rows([SimpleNamespace(id_=1,quantity=qty)])
    with pytest.raises(GuestCartBlocked,match="quantity"):s.validate_rows([SimpleNamespace(id_=1,quantity=qty+1)])


def test_wrong_or_missing_quantity_never_removed_in_finish():
    s,c=setup_guest(53);add(s,1);c.ids=[1];c.quantities={1:2}
    with pytest.raises(GuestCartBlocked,match="quantity"):s.finish(c)
    assert s.pending and not c.removed


def test_repeated_owned_attempts_are_accumulated_before_action():
    s,_=setup_guest(52);add(s,1);s.confirm_modal_transition("close","https://automationexercise.com/product_details/1");add(s,1)
    assert s.attempted_quantities=={1:3}
    s.validate_rows([SimpleNamespace(id_=1,quantity=3)])
    with pytest.raises(GuestCartBlocked,match="quantity"):s.validate_rows([SimpleNamespace(id_=1,quantity=2)])


@pytest.mark.parametrize("qty",[None,"1",0,-1])
def test_unconfirmed_quantity_never_owned(qty):
    s,_=setup_guest(53);add(s,1)
    with pytest.raises(GuestCartBlocked,match="quantity"):s.validate_rows([SimpleNamespace(id_=1,quantity=qty)])


def observed_default_close(**changes):
    return dict(associated=True,modal_unique=True,unique_candidate=True,same_element=True,native_actionable=True,
                button=True,native_type="submit",type_attribute=None,type_attribute_present=False,
                no_form_submit=True,no_form_overrides=True,no_inline_handler=True,no_window_target=True,
                dismiss="modal",bs_dismiss=None)|changes


def test_observed_default_submit_without_form_is_only_narrow_new_close_branch():
    s,_=setup_guest(51)
    s.verify_cart_modal_evidence("#cartModal button.close-modal",observed_default_close())


@pytest.mark.parametrize("changes",[
    dict(type_attribute="submit",type_attribute_present=True),
    dict(type_attribute="",type_attribute_present=True),dict(no_form_submit=False),
    dict(no_form_overrides=False),dict(no_inline_handler=False),dict(no_window_target=False),
    dict(bs_dismiss="modal"),dict(unique_candidate=False),dict(same_element=False),
    dict(native_actionable=False),dict(native_type="reset"),dict(dismiss=None)])
def test_default_submit_close_rejects_actual_form_or_unknown_control(changes):
    s,_=setup_guest(51)
    with pytest.raises(GuestCartBlocked):s.verify_cart_modal_evidence("#cartModal button.close-modal",observed_default_close(**changes))


def modal_detail_double(after_route="/product_details/1",modal_visible=False,timeout=False):
    from pages.catalog import Detail
    from selenium.common.exceptions import TimeoutException
    guest=SimpleNamespace(blocked=False,anonymous_checks=0)
    def stop(message):
        guest.blocked=True
        raise GuestCartBlocked(message)
    guest.stop=stop
    guest.verify_modal_product_route=lambda _:None
    guest.confirm_modal_transition=lambda *_:None
    def anonymous(_):guest.anonymous_checks+=1
    guest._anonymous=anonymous
    driver=SimpleNamespace(current_url="https://automationexercise.com/product_details/1",qa_guest_cart_session=guest,
                           find_elements=lambda *_:[SimpleNamespace(is_displayed=lambda:modal_visible)])
    p=Detail(driver)
    p.require_clear_consent=lambda:None
    p.click=lambda _:setattr(driver,"current_url","https://automationexercise.com"+after_route)
    def wait(_):
        if timeout:raise TimeoutException("test double")
        return True
    p.wait=SimpleNamespace(until=wait)
    return p,guest


def test_modal_close_requires_same_route_single_hidden_and_anon():
    p,guest=modal_detail_double()
    assert p.continue_shopping() is p and guest.anonymous_checks==1 and not guest.blocked


@pytest.mark.parametrize("route,visible",[("/view_cart",False),("/product_details/1",True)])
def test_modal_close_postcondition_holds_on_route_or_visible_modal(route,visible):
    p,guest=modal_detail_double(route,visible)
    with pytest.raises(GuestCartBlocked):p.continue_shopping()
    assert guest.blocked


def test_modal_close_wait_timeout_latches_guest_before_any_cleanup():
    from selenium.common.exceptions import TimeoutException
    p,guest=modal_detail_double(timeout=True)
    with pytest.raises(TimeoutException):p.continue_shopping()
    assert guest.blocked and p.driver.qa_navigation_halted


@pytest.mark.parametrize("route",[
    "https://automationexercise.com/product_details/1?x=1",
    "https://automationexercise.com/product_details/1#google_vignette",
    "https://automationexercise.com/product_details/2",
    "https://automationexercise.com/view_cart",
    "https://example.invalid/product_details/1"])
def test_modal_action_requires_exact_already_attempted_product_route(route):
    s,_=setup_guest(51);add(s,1)
    s.verify_modal_product_route("https://automationexercise.com/product_details/1")
    with pytest.raises(GuestCartBlocked,match="attempted product route"):s.verify_modal_product_route(route)


def test_second_add_requires_previous_confirmed_modal_transition():
    s,_=setup_guest(51);add(s,1)
    with pytest.raises(GuestCartBlocked,match="modal transition"):s.guard_click(".product-information .cart")


def test_modal_action_route_latest_attempt_not_any_previous_owned_id():
    s,_=setup_guest(51);add(s,1)
    s.confirm_modal_transition("close","https://automationexercise.com/product_details/1")
    add(s,2)
    s.verify_modal_product_route("https://automationexercise.com/product_details/2")
    with pytest.raises(GuestCartBlocked,match="attempted product route"):s.verify_modal_product_route("https://automationexercise.com/product_details/1")


def test_modal_transition_must_be_exact_view_cart_destination():
    s,_=setup_guest(51);add(s,1)
    with pytest.raises(GuestCartBlocked,match="transition not exact"):s.confirm_modal_transition("view_cart","https://automationexercise.com/view_cart#other")


@pytest.mark.parametrize("changes",[
    dict(unique_candidate=False),dict(same_element=False),dict(cart_container=False),
    dict(native_actionable=False),dict(no_form_submit=False),dict(no_inline_handler=False)])
def test_guest_proceed_requires_native_unique_cart_anchor(changes):
    s,_=setup_guest(57)
    valid=dict(anchor=True,unique_candidate=True,same_element=True,cart_container=True,native_actionable=True,
               no_form_submit=True,no_inline_handler=True,href=None,toggle="modal",target="#checkoutModal",no_window_target=True,modal_unique=True)
    s.verify_proceed_evidence(valid)
    with pytest.raises(GuestCartBlocked):s.verify_proceed_evidence(valid|changes)


def valid_invite_link(**changes):
    return dict(anchor=True,unique_candidate=True,same_element=True,associated=True,modal_visible=True,
                native_actionable=True,no_form_submit=True,no_inline_handler=True,
                href="https://automationexercise.com/login",target="",base_target="")|changes

@pytest.mark.parametrize("changes",[
    dict(unique_candidate=False),dict(same_element=False),dict(associated=False),dict(modal_visible=False),
    dict(native_actionable=False),dict(no_form_submit=False),dict(no_inline_handler=False),
    dict(href="https://automationexercise.com/signup"),dict(target="_blank"),dict(base_target="_blank")])
def test_invitation_navigation_only_unique_native_login_anchor(changes):
    s,_=setup_guest(58);s.invitation_verified=True
    s.verify_login_link_evidence(valid_invite_link())
    with pytest.raises(GuestCartBlocked):s.verify_login_link_evidence(valid_invite_link(**changes))


def test_invitation_link_requires_positive_verified_modal():
    s,_=setup_guest(58)
    with pytest.raises(GuestCartBlocked):s.guard_click("#checkoutModal a[href='/login']")


@pytest.mark.parametrize("url",["https://automationexercise.com/view_cart?x=1","https://automationexercise.com/view_cart#google_vignette","https://automationexercise.com/login"])
def test_invitation_pre_route_requires_exact_cart_no_parameters(url):
    s,_=setup_guest(57)
    p=SimpleNamespace(require_clear_consent=lambda:None,driver=SimpleNamespace(current_url=url))
    with pytest.raises(GuestCartBlocked,match="route not exact"):s._exact_guest_route(p,"/view_cart")


def invitation_page_double(modal_count=1,link_count=1,modal_visible=True,url="https://automationexercise.com/view_cart"):
    modal=SimpleNamespace(is_displayed=lambda:modal_visible,text="Register / Login")
    link=SimpleNamespace(is_displayed=lambda:True,is_enabled=lambda:True,get_attribute=lambda _: "https://automationexercise.com/login")
    driver=SimpleNamespace(current_url=url,execute_script=lambda *_:{"distinct":True,"login_native":True,"signup_native":True})
    def controls(_by,selector):
        if selector=="#checkoutModal":return [modal]*modal_count
        if selector=="#checkoutModal a[href='/login']":return [link]*link_count
        if selector in {"[data-qa='login-button']","[data-qa='signup-button']"}:return [link]
        return []
    driver.find_elements=controls
    return SimpleNamespace(driver=driver,require_clear_consent=lambda:None,css=lambda s:("css selector",s),exists=lambda _:False)

def test_positive_unique_visible_invitation_postcondition():
    s,_=setup_guest(58);s.proceed_attempted=True;s._anonymous=lambda _:None
    s.confirm_invitation(invitation_page_double())
    assert s.invitation_verified

@pytest.mark.parametrize("changes",[dict(modal_count=2),dict(link_count=2),dict(modal_visible=False)])
def test_wrong_visible_invitation_postcondition_holds(changes):
    s,_=setup_guest(58);s.proceed_attempted=True;s._anonymous=lambda _:None
    with pytest.raises(GuestCartBlocked,match="positive unique visible"):s.confirm_invitation(invitation_page_double(**changes))
    assert not s.invitation_verified

def test_login_postcondition_requires_native_forms_exact_route_and_no_create():
    s,_=setup_guest(58);s.login_link_attempted=True;s._anonymous=lambda _:None
    s.confirm_login_surface(invitation_page_double(url="https://automationexercise.com/login"))
    p=invitation_page_double(url="https://automationexercise.com/login");p.exists=lambda q:q=="[data-qa='create-account']"
    with pytest.raises(GuestCartBlocked,match="registration state"):s.confirm_login_surface(p)


@pytest.mark.parametrize("bad",["distinct","login_native","signup_native"])
def test_guest_login_post_native_distinct_form_contract(bad):
    s,_=setup_guest(58);s.login_link_attempted=True;s._anonymous=lambda _:None
    p=invitation_page_double(url="https://automationexercise.com/login")
    state={"distinct":True,"login_native":True,"signup_native":True};state[bad]=False
    p.driver.execute_script=lambda *_:state
    with pytest.raises(GuestCartBlocked,match="distinct native"):s.confirm_login_surface(p)


def test_login_post_uses_expected_unique_native_form_selectors_without_values():
    s,_=setup_guest(58);s.login_link_attempted=True;s._anonymous=lambda _:None
    p=invitation_page_double(url="https://automationexercise.com/login")
    scripts=[]
    def execute(script):
        scripts.append(script);return {"distinct":True,"login_native":True,"signup_native":True}
    p.driver.execute_script=execute
    s.confirm_login_surface(p)
    assert len(scripts)==1 and '.login-form form' in scripts[0] and '.signup-form form' in scripts[0]
    assert '.value' not in scripts[0] and '.submit(' not in scripts[0]
