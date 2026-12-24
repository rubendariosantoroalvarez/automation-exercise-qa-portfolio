"""Dedicated guest-cart scope. Mutations only to case-owned public products."""
from dataclasses import dataclass,field
from urllib.parse import urlparse
import re

GUEST_CART_ALL_GROUPS = {
    'guest_quantities': (
        'tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-047-one-minimum]',
        'tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-048-two]',
        'tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-049-four]',
        'tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-050-ten]',
    ),
    'guest_item_operations': (
        'tests/ui/test_cart.py::test_ui_051_two_distinct_products',
        'tests/ui/test_cart.py::test_ui_052_repeated_add_accumulates_quantity',
        'tests/ui/test_cart.py::test_ui_053_remove_only_item',
        'tests/ui/test_cart.py::test_ui_054_remove_one_preserves_other',
    ),
    'guest_persistence_invitation': (
        'tests/ui/test_cart.py::test_ui_055_cart_persists_across_refresh',
        'tests/ui/test_cart.py::test_ui_056_cart_continues_shopping',
        'tests/ui/test_cart.py::test_ui_057_guest_checkout_requires_auth',
        'tests/ui/test_cart.py::test_ui_058_guest_checkout_login_link',
    ),
}

# V16 quantities passed; V18 UI051 blocked on modal close and V20 cleanup confirmed.
# No pending close-dependent case until independent read-only control diagnosis.
GUEST_CART_GROUPS={}  # All prior guest scopes retired; UI057/058 HOLD on unverified binding.

# ID ownership, exact add-count cap, quantity values, and guest invitation permissions.
CASES={
    47:({1},1,{1},False),48:({1},1,{2},False),49:({1},1,{4},False),50:({1},1,{10},False),
    51:({1,2},2,{1,2},False),52:({1},2,{1,2},False),53:({1},1,{1},False),
    54:({1,2},2,{1,2},False),55:({1},1,{2},False),56:({1},1,{1},False),
    57:({1},1,{1},True),58:({1},1,{1},True),
}


# Exact sequence is narrower than membership in the case-wide permitted quantity set.
ADD_SEQUENCE={47:((1,1),),48:((1,2),),49:((1,4),),50:((1,10),),
              51:((1,1),(2,2)),52:((1,1),(1,2)),53:((1,1),),
              54:((1,2),(2,1)),55:((1,2),),56:((1,1),),
              57:((1,1),),58:((1,1),)}


class GuestCartBlocked(RuntimeError):
    """Stop when ownership, guest state, or cleanup cannot be confirmed."""


@dataclass
class GuestCartSession:
    case: int
    allowed_ids: set
    max_adds: int
    allowed_quantities: set
    allow_proceed: bool
    prepared: bool=False
    attempted_ids: set=field(default_factory=set)
    attempted_quantities: dict=field(default_factory=dict)
    adds: int=0
    last_attempted_id: int|None=None
    modal_pending: bool=False
    armed_id: int|None=None
    cleanup_confirmed: bool=False
    blocked: bool=False
    proceed_attempted: bool=False
    invitation_verified: bool=False
    login_link_attempted: bool=False

    @classmethod
    def from_node(cls,nodeid,*,policy_only=False):
        groups=GUEST_CART_ALL_GROUPS if policy_only else GUEST_CART_GROUPS
        if nodeid not in {n for group in groups.values() for n in group}:
            raise GuestCartBlocked("GUEST_CART_BLOCKED: node not allowed")
        case=int(re.search(r"(?:UI-|ui_)([0-9]{3})",nodeid).group(1))
        ids,adds,qty,proceed=CASES[case]
        return cls(case,set(ids),adds,set(qty),proceed)

    @property
    def pending(self):
        return bool(self.attempted_ids) and not self.cleanup_confirmed

    def stop(self,message):
        self.blocked=True
        raise GuestCartBlocked("GUEST_CART_BLOCKED: "+message)

    def guard_target(self,path):
        allowed={"/","/view_cart",*(f"/product_details/{i}" for i in self.allowed_ids)}
        if self.case==58:allowed.add("/login")
        if self.blocked or path not in allowed:
            self.stop("unexpected guest route")

    def guard_actual(self,url):
        parsed=urlparse(url)
        if parsed.query or parsed.fragment not in {"","google_vignette"}:
            self.stop("unexpected guest route parameters")
        self.guard_target(parsed.path)

    def guard_click(self,selector):
        if self.blocked or not self.prepared:
            self.stop("guest cart not admitted")
        allowed={".product-information .cart","#cartModal a[href='/view_cart']",
                 "#cartModal button.close-modal",*(f"#product-{i} .cart_quantity_delete" for i in self.attempted_ids)}
        if self.allow_proceed:allowed.add(".check_out")
        if self.case==58:allowed.add("#checkoutModal a[href='/login']")
        if selector not in allowed:self.stop("guest click outside audited case")
        if selector==".check_out" and self.proceed_attempted:self.stop("guest invitation already attempted")
        if selector=="#checkoutModal a[href='/login']" and (not self.invitation_verified or self.login_link_attempted):
            self.stop("guest login navigation lacks verified unique invitation or already attempted")
        if selector==".product-information .cart":
            # Actual registration happens immediately before the normal native click.
            if self.armed_id is not None or self.modal_pending:self.stop("previous guest modal transition not confirmed")

    def guard_fill(self,selector,value):
        if self.blocked or not self.prepared or selector!="#quantity" or not str(value).isdigit() or int(value) not in self.allowed_quantities:
            self.stop("guest quantity outside audited case")

    def register_add(self,url,quantity):
        self.guard_actual(url)
        path=urlparse(url).path
        if not self.prepared or self.armed_id is not None or self.modal_pending or not path.startswith("/product_details/") or self.adds>=self.max_adds:
            self.stop("guest add outside audited budget")
        item=int(path.rsplit("/",1)[1])
        if item not in self.allowed_ids or (item,quantity)!=ADD_SEQUENCE[self.case][self.adds]:
            self.stop("guest product/quantity differs from exact case sequence")
        self.attempted_ids.add(item)  # before request, preserve uncertainty
        self.attempted_quantities[item]=self.attempted_quantities.get(item,0)+quantity
        self.armed_id=item
        self.last_attempted_id=item
        self.modal_pending=True
        self.adds+=1
        self.cleanup_confirmed=False

    def guard_remove(self,item):
        if self.blocked or item not in self.attempted_ids:self.stop("unknown product removal withheld")

    def guard_proceed(self,items):
        self.validate_rows(items)
        if self.modal_pending or not self.allow_proceed or not items or {item.id_ for item in items}-self.attempted_ids or len({item.id_ for item in items})!=len(items):
            self.stop("guest invitation outside owned cart")

    def _anonymous(self,page):
        page.assert_origin()
        page.require_clear_consent()
        if page.exists(".shop-menu a[href='/logout']") or page.exists(".shop-menu a[href='/delete_account']"):
            self.stop("not an anonymous guest")
        markers=page.driver.find_elements(*page.css(".shop-menu a[href='/login']"))
        if len(markers)!=1 or not markers[0].is_displayed() or "Signup / Login" not in markers[0].text:
            self.stop("positive guest header not confirmed")

    def validate_rows(self,rows):
        ids=[row.id_ for row in rows]
        if len(ids)!=len(set(ids)) or set(ids)-self.attempted_ids:
            self.stop("unexpected/duplicate cart line; ownership not confirmed")
        for row in rows:
            qty=getattr(row,"quantity",None)
            if type(qty) is not int or qty<=0 or qty!=self.attempted_quantities.get(row.id_):
                self.stop("cart line quantity differs from exact accumulated owned attempts")

    def verify_add_evidence(self,evidence):
        if not (evidence.get("associated") is True and evidence.get("button") is True
                and evidence.get("no_form_submit") is True and evidence.get("unique_quantity") is True
                and evidence.get("unique_product") is True):
            self.stop("native guest add control association not confirmed")
        quantity=evidence.get("quantity")
        product=evidence.get("product")
        if not isinstance(quantity,str) or not quantity.isdecimal() or not isinstance(product,str) or not product.isdecimal():
            self.stop("guest product/quantity value not confirmed")
        if self.adds>=self.max_adds or (int(product),int(quantity))!=ADD_SEQUENCE[self.case][self.adds]:
            self.stop("guest product/quantity differs from exact case sequence")
        return int(product),int(quantity)

    def verify_proceed_evidence(self,evidence):
        if not (self.allow_proceed and evidence.get("anchor") is True
                and evidence.get("unique_candidate") is True and evidence.get("same_element") is True
                and evidence.get("cart_container") is True and evidence.get("native_actionable") is True
                and evidence.get("no_form_submit") is True and evidence.get("no_inline_handler") is True
                and evidence.get("href") in {None,"","#"}
                and evidence.get("toggle")=="modal" and evidence.get("target")=="#checkoutModal"
                and evidence.get("no_window_target") is True and evidence.get("modal_unique") is True):
            self.stop("guest invitation control not positively associated with known modal")

    def verify_modal_product_route(self,url):
        try:
            actual=urlparse(url)
            expected=f"/product_details/{self.last_attempted_id}"
            valid=(self.modal_pending and self.last_attempted_id in self.attempted_ids and actual.scheme=="https" and actual.hostname=="automationexercise.com"
                   and actual.port in {None,443} and not actual.username and not actual.password
                   and actual.path==expected and not actual.query and not actual.fragment)
        except (ValueError,TypeError):
            valid=False
        if not valid:self.stop("modal native action requires exact already attempted product route without parameters")
    
    def confirm_modal_transition(self,kind,url):
        if not self.modal_pending:self.stop("no pending owned modal transition")
        if kind=="close":
            self.verify_modal_product_route(url)
        elif kind=="view_cart":
            actual=urlparse(url)
            if actual.scheme!="https" or actual.hostname!="automationexercise.com" or actual.port not in {None,443} or actual.username or actual.password or (actual.path,actual.query,actual.fragment)!=("/view_cart","",""):
                self.stop("native view-cart transition not exact")
        else:self.stop("unknown owned modal transition")
        self.modal_pending=False

    def verify_cart_modal_evidence(self,selector,evidence):
        if not (evidence.get("associated") is True and evidence.get("modal_unique") is True
                and evidence.get("unique_candidate") is True and evidence.get("same_element") is True
                and evidence.get("native_actionable") is True):
            self.stop("native cart modal unique visible association not verified")
        if selector=="#cartModal a[href='/view_cart']":
            if not (evidence.get("anchor") is True and evidence.get("href")=="https://automationexercise.com/view_cart"
                    and evidence.get("no_window_target") is True):
                self.stop("native view-cart link destination not verified")
        elif selector=="#cartModal button.close-modal":
            button_type=(evidence.get("native_type")=="button" and evidence.get("type_attribute")=="button"
                         and evidence.get("type_attribute_present") is True)
            observed_native_default=(evidence.get("native_type")=="submit"
                         and evidence.get("type_attribute") is None
                         and evidence.get("type_attribute_present") is False)
            if not (evidence.get("button") is True and (button_type or observed_native_default)
                    and evidence.get("no_form_submit") is True and evidence.get("no_form_overrides") is True
                    and evidence.get("no_inline_handler") is True and evidence.get("no_window_target") is True
                    and evidence.get("dismiss")=="modal" and evidence.get("bs_dismiss") in {None,""}):
                self.stop("native modal close control not verified")
        else:self.stop("unexpected native cart modal control")

    def _exact_guest_route(self,page,path):
        page.require_clear_consent()
        actual=urlparse(page.driver.current_url)
        if (actual.scheme!="https" or actual.hostname!="automationexercise.com" or actual.port not in {None,443}
                or actual.username or actual.password or (actual.path,actual.query,actual.fragment)!=(path,"","")):
            self.stop("guest invitation route not exact")

    def confirm_invitation(self,page):
        self._exact_guest_route(page,"/view_cart")
        self._anonymous(page)
        modals=page.driver.find_elements(*page.css("#checkoutModal"))
        links=page.driver.find_elements(*page.css("#checkoutModal a[href='/login']"))
        if (not self.proceed_attempted or len(modals)!=1 or len(links)!=1
                or not modals[0].is_displayed() or "Register / Login" not in modals[0].text
                or not links[0].is_displayed() or not links[0].is_enabled()
                or links[0].get_attribute("href")!="https://automationexercise.com/login"):
            self.stop("positive unique visible guest invitation not verified")
        self.invitation_verified=True

    def verify_login_link_evidence(self,evidence):
        if not (self.invitation_verified and evidence.get("anchor") is True
                and evidence.get("unique_candidate") is True and evidence.get("same_element") is True
                and evidence.get("associated") is True and evidence.get("modal_visible") is True
                and evidence.get("native_actionable") is True and evidence.get("no_form_submit") is True
                and evidence.get("no_inline_handler") is True
                and evidence.get("href")=="https://automationexercise.com/login"
                and evidence.get("target") in {"","_self"} and evidence.get("base_target") in {"","_self"}):
            self.stop("guest native login invitation link not uniquely verified")

    def confirm_login_surface(self,page):
        self._exact_guest_route(page,"/login")
        self._anonymous(page)
        if not self.login_link_attempted or page.exists("[data-qa='create-account']") or page.exists("[data-qa='account-created']"):
            self.stop("guest login surface unexpected registration state")
        for selector in ("[data-qa='login-button']","[data-qa='signup-button']"):
            controls=page.driver.find_elements(*page.css(selector))
            if len(controls)!=1 or not controls[0].is_displayed() or not controls[0].is_enabled():
                self.stop("positive unique anonymous native forms not verified")
        # Actual distinct native forms, read-only association/action/type checks.
        # No credential field values and no form submission.
        native=page.driver.execute_script("""
          const one=s=>{const nodes=document.querySelectorAll(s);return nodes.length===1?nodes[0]:null};
          const l=one("[data-qa='login-button']"),s=one("[data-qa='signup-button']");
          const lf=one(".login-form form"),sf=one(".signup-form form");
          const visible=e=>!!e && !!e.getClientRects().length && getComputedStyle(e).visibility==='visible' && getComputedStyle(e).display!=='none';
          if(!l||!s||!lf||!sf||l.form!==lf||s.form!==sf||!visible(lf)||!visible(sf))return {distinct:false};
          const base=document.querySelector('base[target]');
          const valid=(button,path,first,second,firstType,secondType)=>{
             const f=button.form,a=one(first),b=one(second);
             return f.tagName==='FORM' && button.tagName==='BUTTON' && button.type==='submit' && !button.disabled
                && !!a && !!b && visible(a) && visible(b) && a.form===f && b.form===f && a.type===firstType && b.type===secondType
                && a.required && b.required && !a.disabled && !b.disabled
                && f.action==='https://automationexercise.com'+path && f.method==='post'
                && !f.noValidate && !button.formNoValidate
                && !['formaction','formmethod','formtarget','formenctype'].some(x=>button.hasAttribute(x))
                && (!f.target || f.target==='_self') && (!base || !base.target || base.target==='_self');
          };
          return {distinct:lf!==sf && l.form===lf && s.form===sf,
             login_native:valid(l,'/login',"[data-qa='login-email']","[data-qa='login-password']",'email','password'),
             signup_native:valid(s,'/signup',"[data-qa='signup-name']","[data-qa='signup-email']",'text','email')};
        """)
        if not (native.get("distinct") is True and native.get("login_native") is True and native.get("signup_native") is True):
            self.stop("distinct native anonymous login/signup forms not confirmed")

    def before_click(self,page,selector,element):
        self._anonymous(page)
        if selector==".product-information .cart":
            evidence=page.driver.execute_script("""
              const b=arguments[0],root=b.closest('.product-information');
              const qs=root ? root.querySelectorAll('input#quantity') : [];
              const ps=root ? root.querySelectorAll('input[name=product_id]') : [];
              return {associated:!!root && root.contains(b) && root.querySelectorAll('.cart').length===1,
                      button:b.tagName==='BUTTON' && !b.disabled && b.type==='button',
                      no_form_submit:!b.form || b.type==='button',
                      unique_quantity:qs.length===1, unique_product:ps.length===1,
                      quantity:qs.length===1 ? qs[0].value : null,
                      product:ps.length===1 ? ps[0].value : null};
            """,element)
            item,qty=self.verify_add_evidence(evidence)
            if urlparse(page.driver.current_url).path!=f"/product_details/{item}":
                self.stop("guest product control differs from actual route")
            self.register_add(page.driver.current_url,qty)
            self.armed_id=None # consumed before actual request; ownership remains recorded
        elif selector==".check_out":
            from pages.cart import Cart
            self._exact_guest_route(page,"/view_cart")
            self.guard_proceed(Cart(page.driver).items())
            evidence=page.driver.execute_script("""
              const a=arguments[0],base=document.querySelector('base[target]');
              const controls=document.querySelectorAll('.check_out'), containers=document.querySelectorAll('#do_action');
              return {anchor:a.tagName==='A', href:a.getAttribute('href'),
                      unique_candidate:controls.length===1,same_element:controls.length===1 && controls[0]===a,
                      cart_container:containers.length===1 && a.closest('#do_action')===containers[0] && document.querySelectorAll('#cart_info_table').length===1,
                      no_form_submit:!a.closest('form') && !a.hasAttribute('form'),
                      no_inline_handler:!a.hasAttribute('onclick'),
                      toggle:a.getAttribute('data-toggle'),target:a.getAttribute('data-target'),
                      no_window_target:(!a.target || a.target==='_self') && (!base || !base.target || base.target==='_self'),
                      modal_unique:document.querySelectorAll('#checkoutModal').length===1};
            """,element)
            evidence["native_actionable"]=bool(element.is_displayed() and element.is_enabled())
            self.verify_proceed_evidence(evidence)
            self.proceed_attempted=True
        elif selector in {"#cartModal a[href='/view_cart']","#cartModal button.close-modal"}:
            self.verify_modal_product_route(page.driver.current_url)
            ev=page.driver.execute_script("""
              const [b,selector]=arguments,root=b.closest('#cartModal'),base=document.querySelector('base[target]');
              const controls=document.querySelectorAll(selector);
              return {associated:!!root && root.contains(b),modal_unique:document.querySelectorAll('#cartModal').length===1,
                      unique_candidate:controls.length===1,same_element:controls.length===1 && controls[0]===b,
                      anchor:b.tagName==='A',href:b.href||'',
                      no_window_target:(!b.getAttribute('target')||b.getAttribute('target')==='_self') && (!base||!base.target||base.target==='_self'),
                      button:b.tagName==='BUTTON' && !b.disabled,
                      native_type:b.type||'',type_attribute:b.getAttribute('type'),type_attribute_present:b.hasAttribute('type'),
                      no_form_submit:!b.form && !b.closest('form') && !b.hasAttribute('form'),
                      no_form_overrides:!['formaction','formmethod','formtarget','formenctype','formnovalidate'].some(x=>b.hasAttribute(x)),
                      no_inline_handler:!b.hasAttribute('onclick'),dismiss:b.getAttribute('data-dismiss'),bs_dismiss:b.getAttribute('data-bs-dismiss')};
            """,element,selector)
            ev["native_actionable"]=bool(element.is_displayed() and element.is_enabled())
            self.verify_cart_modal_evidence(selector,ev)
            if selector=="#cartModal button.close-modal":
                print("QA_GUEST_CART_MODAL: unique native close control verified; "+
                      ("observed-default-submit-without-form" if ev["native_type"]=="submit" else "explicit-button"))
        elif selector.endswith(" .cart_quantity_delete"):
            from pages.cart import Cart
            item=int(selector.split("#product-")[1].split()[0])
            self.guard_remove(item)
            rows=Cart(page.driver).items()
            if sum(row.id_==item for row in rows)!=1:
                self.stop("guest remove row not uniquely owned")
            from support.native_cart_controls import read_remove_evidence,remove_evidence_valid
            if not remove_evidence_valid(read_remove_evidence(page,element,item),item):
                self.stop("native guest removal control not uniquely associated with owned row/table")
        elif selector=="#checkoutModal a[href='/login']":
            self.confirm_invitation(page)  # exact cart route, real visible modal, anonymous.
            ev=page.driver.execute_script("""
              const a=arguments[0],base=document.querySelector('base[target]');
              const modals=document.querySelectorAll('#checkoutModal'),links=document.querySelectorAll("#checkoutModal a[href='/login']");
              const modal=modals.length===1 ? modals[0] : null;
              return {anchor:a.tagName==='A',associated:!!modal && a.closest('#checkoutModal')===modal,
                      unique_candidate:links.length===1,same_element:links.length===1 && links[0]===a,
                      modal_visible:!!modal && !!modal.getClientRects().length && getComputedStyle(modal).visibility==='visible' && getComputedStyle(modal).display!=='none',
                      no_form_submit:!a.closest('form') && !a.hasAttribute('form'),no_inline_handler:!a.hasAttribute('onclick'),
                      href:a.href,target:a.target||'',base_target:base ? base.target||'' : ''};
            """,element)
            ev["native_actionable"]=bool(element.is_displayed() and element.is_enabled())
            self.verify_login_link_evidence(ev)
            self.login_link_attempted=True

    def _empty(self,cart):
        rows=cart.items()
        self.validate_rows(rows)
        return not rows and cart.visible("#empty_cart").is_displayed()

    def prepare(self,cart):
        if self.prepared:self.stop("guest preflight repeated")
        cart.open()
        self._anonymous(cart)
        if not self._empty(cart):self.stop("initial cart not observably empty")
        self.prepared=True
        self.cleanup_confirmed=True
        print("QA_GUEST_CART: anonymous empty cart verified before case")

    def finish(self,cart):
        if not self.attempted_ids:
            return
        if self.blocked or getattr(cart.driver,"qa_consent_blocked",False) or getattr(cart.driver,"qa_navigation_halted",False):
            self.stop("cleanup withheld because state/origin/availability uncertain")
        try:
            cart.open()
            self._anonymous(cart)
            items=cart.items()
            self.validate_rows(items)
            ids={item.id_ for item in items}
            if ids-self.attempted_ids or len(ids)!=len(items):
                self.stop("unexpected/duplicate cart line; no unknown item removed")
            for item in sorted(ids):
                self.guard_remove(item)
                cart.remove(item)
            self._anonymous(cart)
            if not self._empty(cart):
                self.stop("guest cart empty state not confirmed")
            self.cleanup_confirmed=True
            print("QA_GUEST_CART: own cart lines retired and empty state verified")
        except Exception:
            self.blocked=True
            raise
