"""One unique owned identity, bounded API lifecycle and case-specific UI guard."""
from urllib.parse import urlparse
import re
from api.client import ApiClient, assert_contract
from support.settings import pace
from pages.consent import QAConsentApproval
from support.negative_auth import native_form_evidence,verify_native_form

OWN_UI_ALL_GROUPS={
    'own_registration_surface': (
        'tests/ui/test_owned_account_checkout.py::test_ui_059_registration_enter_account_information',
    ),
    'own_identity': (
        'tests/ui/test_owned_account_checkout.py::test_ui_060_valid_login',
        'tests/ui/test_owned_account_checkout.py::test_ui_061_logout',
        'tests/ui/test_owned_account_checkout.py::test_ui_062_wrong_password_known_account',
        'tests/ui/test_owned_account_checkout.py::test_ui_063_duplicate_signup_own_email',
    ),
    'own_checkout_review': (
        'tests/ui/test_owned_account_checkout.py::test_ui_064_checkout_address_and_order_summary',
        'tests/ui/test_owned_account_checkout.py::test_ui_065_checkout_payment_entry_visible_without_submit',
    ),
    'own_register_delete': (
        'tests/ui/test_owned_account_checkout.py::test_ui_066_register_and_delete_synthetic_user',
    ),
}


# Final stateful continuation retired. Historical full inventory stays for policy tests.
OWN_UI_GROUPS={}

def pre_record_anonymous_ready(page):
    """Wait for positive exact root state before creating even a private record."""
    from selenium.common.exceptions import TimeoutException,StaleElementReferenceException
    def ready(driver):
        page.require_clear_consent()
        if driver.current_url!="https://automationexercise.com/":
            raise OwnedUIBlocked("OWN_UI_BLOCKED: exact anonymous root route not confirmed before record")
        if any(driver.find_elements(*page.css(sel)) for sel in (
            ".shop-menu a[href='/logout']", ".shop-menu a[href='/delete_account']",
            "[data-qa='account-created']", "[data-qa='account-deleted']", "[data-qa='create-account']"
        )):
            raise OwnedUIBlocked("OWN_UI_BLOCKED: unexpected account surface before record")
        try:
            markers=driver.find_elements(*page.css(".shop-menu a[href='/login']"))
            return len(markers)==1 and markers[0].is_displayed() and "Signup / Login" in markers[0].text
        except StaleElementReferenceException:return False
    print("OWN_UI_PREFLIGHT: wait positive anonymous root before private record")
    try:
        page.wait.until(ready)
    except TimeoutException:
        raise OwnedUIBlocked("OWN_UI_BLOCKED: positive anonymous header not confirmed before record; no effect requested") from None
    print("OWN_UI_PREFLIGHT: positive anonymous root confirmed before private record")



def require_no_pending_recovery(parent):
    """Provision only the empty report parent; never inspect private record contents."""
    from pathlib import Path
    from support.recovery import RecoveryUnavailable
    parent=Path(parent)
    parent.mkdir(exist_ok=True)
    if parent.is_symlink() or not parent.is_dir():
        raise RecoveryUnavailable("Unsafe report parent")
    pending=parent/"private-recovery"
    if pending.is_symlink() or (pending.exists() and (not pending.is_dir() or any(pending.iterdir()))):
        raise RecoveryUnavailable("Prior recovery remains; no new account")


class OwnedUIBlocked(RuntimeError):
    """Stop without retiring recovery or attempting unknown effects."""


class OwnedUISession:
    def __init__(self,nodeid,account,record,client=None,*,policy_only=False):
        groups=OWN_UI_ALL_GROUPS if policy_only else OWN_UI_GROUPS
        if nodeid not in {n for group in groups.values() for n in group}:
            raise OwnedUIBlocked("OWN_UI_BLOCKED: unauthorized node")
        self.case=int(re.search(r"ui_([0-9]{3})",nodeid).group(1))
        if not re.fullmatch(r"qa-portfolio-[a-f0-9]{32}@example[.]invalid",account.email):
            raise OwnedUIBlocked("OWN_UI_BLOCKED: non-synthetic identity")
        self.account,self.record=account,record
        self.client=client if client is not None else ApiClient()
        self.api_attempts=0
        self.attempted=False
        self.signup_attempted=False
        self.creation_attempted=False
        self.creation_confirmed=False
        self.delete_attempted=False
        self.delete_response_confirmed=False
        self.retired=False
        self.blocked=False
        self.login_attempted=False
        self.logout_attempted=False
        self.logout_confirmed=False
        self.identity_post_confirmed=False
        self.registration_surface_confirmed=False
        self.cart_prepared=False
        self.own_cart_attempted=False
        self.own_cart_armed=False
        self.own_cart_modal_pending=False
        self.own_checkout_attempted=False
        self.own_checkout_confirmed=False
        self.own_checkout_refused=False
        self.own_cart_cleaned=False

    def __repr__(self):
        return "<OwnedUISession private synthetic identity>"

    @property
    def pending(self):
        return not self.retired

    def stop(self,message):
        self.blocked=True
        raise OwnedUIBlocked("OWN_UI_BLOCKED: "+message)

    def guard_navigation(self,path):
        # Effectful destinations are allowable only as observed results of a
        # verified native UI action; never direct GET navigation.
        if path in {"/delete_account","/logout","/checkout","/signup","/account_created","/account_deleted"}:
            self.stop("direct navigation to effectful owned route withheld")
        self.guard_target(path)

    def guard_target(self,path):
        allowed={"/","/login"}
        if self.case in {59,63,66}:allowed.add("/signup")
        if self.case==66:allowed.update({"/account_created","/delete_account","/account_deleted"})
        if self.case in {60,61,62,63,64,65}:allowed.add("/logout")
        if self.case in {64,65}:allowed.update({"/view_cart","/product_details/1","/checkout"})
        if self.blocked or path not in allowed:self.stop("unexpected owned UI route")

    def guard_actual(self,url):
        parsed=urlparse(url)
        if parsed.query or parsed.fragment not in {"","google_vignette"}:
            self.stop("unexpected owned UI route parameters")
        self.guard_target(parsed.path)

    def guard_click(self,selector):
        if self.blocked:self.stop("owned case held")
        allowed=set()
        if self.case in {59,63,66}:allowed.add("[data-qa='signup-button']")
        if self.case in {60,61,62,64,65,66}:allowed.add("[data-qa='login-button']")
        if self.case==66:
            allowed.update({"#id_gender1","[data-qa='create-account']","[data-qa='continue-button']",".shop-menu a[href='/delete_account']"})
        if self.case in {60,61,62,63,64,65}:allowed.add(".shop-menu a[href='/logout']")
        if self.case in {64,65}:allowed.update({".product-information .cart","#cartModal a[href='/view_cart']", "#product-1 .cart_quantity_delete",".check_out"})
        if selector not in allowed:self.stop("click outside owned case, no payment or external form")
        if selector=="[data-qa='signup-button']":
            if self.signup_attempted:self.stop("signup already attempted")
            self.signup_attempted=True;self.attempted=True
        elif selector=="[data-qa='create-account']":
            if not self.signup_attempted or self.creation_attempted:self.stop("creation not uniquely admitted")
            self.creation_attempted=True;self.attempted=True
        elif selector==".shop-menu a[href='/delete_account']":
            if not self.creation_confirmed or self.delete_attempted:self.stop("UI deletion withheld")
            self.delete_attempted=True
        elif selector==".shop-menu a[href='/logout']":
            if self.logout_attempted:self.stop("second UI logout withheld")
            self.logout_attempted=True
        elif selector=="[data-qa='login-button']":
            if self.login_attempted:self.stop("second UI login withheld")
            self.login_attempted=True
        elif selector==".product-information .cart":
            if self.own_cart_attempted:self.stop("owned cart add already attempted")
        elif selector=="#cartModal a[href='/view_cart']":
            if not self.own_cart_modal_pending:self.stop("owned view cart lacks pending exact modal")
        elif selector==".check_out":
            if self.own_checkout_attempted or self.own_checkout_refused or self.own_cart_modal_pending:self.stop("owned checkout not uniquely admitted")
        elif selector=="#product-1 .cart_quantity_delete" and not self.own_cart_attempted:
            self.stop("owned cart removal without attempted product")

    def guard_fill(self,selector,value):
        allowed={}
        if self.case in {59,63,66}:
            allowed.update({"[data-qa='signup-name']":self.account.name,"[data-qa='signup-email']":self.account.email})
        if self.case in {60,61,62,64,65,66}:
            allowed.update({"[data-qa='login-email']":self.account.email,
                            "[data-qa='login-password']":"Wrong-"+self.account.password if self.case==62 else self.account.password})
        if self.case==66:
            for qa,field in (("password","password"),("first_name","firstname"),("last_name","lastname"),("company","company"),
                             ("address","address1"),("address2","address2"),("state","state"),("city","city"),
                             ("zipcode","zipcode"),("mobile_number","mobile_number")):
                allowed[f"[data-qa='{qa}']"]=getattr(self.account,field)
        if self.case in {64,65}:allowed["#quantity"]="2"
        if self.blocked or selector not in allowed or str(value)!=allowed[selector]:
            self.stop("form value outside owned synthetic scope")

    def guard_select(self,selector,value):
        allowed={"[data-qa='days']":self.account.birth_date,"[data-qa='months']":self.account.birth_month,
                 "[data-qa='years']":self.account.birth_year,"[data-qa='country']":self.account.country}
        if self.blocked or self.case!=66 or allowed.get(selector)!=str(value):
            self.stop("registration selection outside owned scope")

    def prepare_owned_cart(self,cart,page):
        if self.case not in {64,65} or self.cart_prepared:
            self.stop("owned cart preflight not admitted")
        self.assert_owned_login_ui(page)
        cart.open()
        self._exact_surface(cart,"/view_cart")
        self.assert_owned_login_ui(cart)
        if cart.items() or not cart.visible("#empty_cart").is_displayed():
            self.stop("owned initial cart not observably empty")
        self.cart_prepared=True

    def register_cart_add(self,url):
        self.guard_actual(url)
        if self.case not in {64,65} or not self.cart_prepared or self.own_cart_attempted or url!="https://automationexercise.com/product_details/1":
            self.stop("cart add outside owned case")
        self.own_cart_attempted=True;self.own_cart_armed=True;self.own_cart_modal_pending=True

    def guard_cart_remove(self,item):
        if self.blocked or not self.own_cart_attempted or item!=1:self.stop("unknown owned cart removal withheld")

    def guard_cart_proceed(self,items):
        if self.case not in {64,65} or not self.own_cart_attempted or self.own_cart_modal_pending or len(items)!=1 or items[0].id_!=1 or items[0].quantity!=2:
            self.stop("checkout review outside exact owned cart")

    def confirm_owned_view_cart(self,page):
        self._exact_surface(page,"/view_cart")
        self.assert_owned_login_ui(page)
        if not self.own_cart_modal_pending:self.stop("missing exact owned modal transition")
        self.own_cart_modal_pending=False

    def confirm_owned_checkout(self,page):
        self._exact_surface(page,"/checkout")
        self.assert_owned_login_ui(page)
        if not self.own_checkout_attempted:self.stop("owned checkout transition without admission")
        self.own_checkout_confirmed=True

    def _browser_boundary(self,driver):
        from pages.base import Page
        approval=getattr(driver,"qa_consent_approval",None)
        if not isinstance(approval,QAConsentApproval) or approval.batch or approval.admissions!=1 or not approval.exact_practice_origin(driver):
            self.stop("fresh exact owned QA browser boundary not confirmed")
        try:
            Page(driver).require_clear_consent()
        except Exception:
            self.stop("owned QA origin/profile/consent boundary uncertain")

    def _healthy(self,driver):
        if self.blocked or self.client.halted or getattr(driver,"qa_consent_blocked",False) or getattr(driver,"qa_navigation_halted",False):
            self.stop("unverified availability/origin/consent; keep private recovery")
        self._browser_boundary(driver)

    def _call(self,driver,method,endpoint,**kwargs):
        self._healthy(driver)
        if self.api_attempts>=(8 if 60<=self.case<=65 else 2 if self.case==59 else 4):self.stop("owned API lifecycle budget exceeded")
        self.api_attempts+=1
        pace()
        self._healthy(driver)
        try:
            return self.client.call(method,endpoint,**kwargs)
        except Exception:
            self.blocked=True
            raise

    def _expect(self,result,code):
        try:assert_contract(result,code)
        except Exception:
            self.blocked=True
            raise

    def _verify_own(self,driver):
        self._expect(self._call(driver,"POST","/api/verifyLogin",data=self.account.login_fields()),200)
        result=self._call(driver,"GET","/api/getUserDetailByEmail",params={"email":self.account.email})
        self._expect(result,200)
        user=result.payload.get("user",{})
        if not isinstance(user,dict) or user.get("email")!=self.account.email or user.get("name")!=self.account.name:
            self.stop("own identity verification mismatch, values withheld")

    def _verify_absent(self,driver,postcheck=None):
        if postcheck:postcheck()
        self._expect(self._call(driver,"POST","/api/verifyLogin",data=self.account.login_fields(),cleanup=True),404)
        result=self._call(driver,"GET","/api/getUserDetailByEmail",params={"email":self.account.email},cleanup=True)
        self._expect(result,404)
        if result.payload.get("user"):self.stop("own detail still exists")
        if postcheck:postcheck()
        self.record.confirm_cleaned()
        self.retired=True
        print("QA_OWN_UI: own login404 and detail404 confirmed; private record retired")

    def is_logged(self,page):
        page.assert_origin()
        return page.exists(".shop-menu a[href='/logout']")

    def assert_owned_login_ui(self,page):
        page.require_clear_consent()
        owners=page.driver.find_elements(*page.css(".shop-menu a:has(b) b"))
        logout=page.driver.find_elements(*page.css(".shop-menu a[href='/logout']"))
        if (len(owners)!=1 or len(logout)!=1 or not owners[0].is_displayed()
                or not logout[0].is_displayed() or owners[0].text.strip()!=self.account.name):
            self.stop("owned UI login not uniquely confirmed, values withheld")

    def assert_anonymous_ui(self,page):
        page.require_clear_consent()
        if self.is_logged(page) or page.exists(".shop-menu a[href='/delete_account']"):
            self.stop("positive anonymous UI session not confirmed")
        markers=page.driver.find_elements(*page.css(".shop-menu a[href='/login']"))
        if len(markers)!=1 or not markers[0].is_displayed() or "Signup / Login" not in markers[0].text:
            self.stop("positive anonymous header not confirmed")

    def validate_rows(self,rows):
        ids=[row.id_ for row in rows]
        if len(ids)!=len(set(ids)) or set(ids)-({1} if self.own_cart_attempted else set()):
            self.stop("unknown/duplicate owned cart line")
        for row in rows:
            qty=getattr(row,"quantity",None)
            if type(qty) is not int or qty!=2:
                self.stop("owned cart quantity differs from exact attempted quantity")

    def _exact_anchor(self,page,element,path,*,checkout_probe=False):
        self._healthy(page.driver)
        current=page.driver.current_url
        allowed={"/logout":{"/","/login"},"/delete_account":{"/","/login"},"/checkout":{"/view_cart"},"/view_cart":{"/product_details/1"},"/":{"/account_created"}}
        if path=="/logout" and self.case in {64,65} and self.own_cart_cleaned:
            allowed["/logout"].add("/view_cart")  # only after exact own cart empty confirmation
        if current not in {"https://automationexercise.com"+p for p in allowed.get(path,set())}:
            self.stop("owned native link source not confirmed")
        selector={k:v for k,v in (("/logout",".shop-menu a[href='/logout']"),("/delete_account",".shop-menu a[href='/delete_account']"),("/checkout",".check_out"),("/view_cart","#cartModal a[href='/view_cart']"),("/","[data-qa='continue-button']"))}[path]
        container={k:v for k,v in (("/logout",".shop-menu"),("/delete_account",".shop-menu"),("/checkout","#do_action"),("/view_cart","#cartModal"),("/","section"))}[path]
        evidence=page.driver.execute_script("""
          const [a,selector,container]=arguments,base=document.querySelector('base[target]'),matches=document.querySelectorAll(selector), roots=document.querySelectorAll(container);
          return {anchor:a.tagName==='A',href:a.href,target:a.target||'',base:base ? base.target||'' : '',
            unique:matches.length===1 && matches[0]===a,associated:roots.length===1&&roots[0].contains(a),
            actionable:!!a.getClientRects().length&&!a.matches(':disabled')&&a.getAttribute('aria-disabled')!=='true',
            no_form:!a.closest('form')&&!a.hasAttribute('form'),
            no_inline:!Array.from(a.attributes).some(x=>x.name.startsWith('on'))};
        """,element,selector,container)
        if not (all(evidence.get(k) is True for k in ("anchor","unique","associated","actionable","no_form","no_inline"))
                and evidence.get("href")=="https://automationexercise.com"+path
                and evidence.get("target") in {"","_self"} and evidence.get("base") in {"","_self"}):
            # Only checkout may report a pre-dispatch refusal to its caller.
            # Never click, and never turn this into a functional pass.
            if checkout_probe and path=="/checkout":return False
            self.stop("owned native link destination not confirmed")
        return True

    def refuse_checkout_before_dispatch(self,page,items):
        self._exact_surface(page,"/view_cart")
        self.assert_owned_login_ui(page)
        if self.own_checkout_attempted or self.own_checkout_refused or self.blocked or not self.creation_confirmed:
            self.stop("uncertain checkout transition; retain recovery")
        self.guard_cart_proceed(items)
        self.own_checkout_refused=True
        print("QA_OWN_UI: native checkout unavailable before dispatch; only exact owned cleanup admitted")
        raise OwnedUIBlocked("OWN_UI_BLOCKED: exact native checkout destination not confirmed; no checkout dispatched")

    def confirm_anonymous_effect(self,page,path):
        self._exact_surface(page,path)
        self.assert_anonymous_ui(page)
        if any(page.exists(q) for q in ("[data-qa='account-created']","[data-qa='create-account']",".shop-menu a[href='/delete_account']")):
            self.stop("unexpected account/create state after authentication attempt")

    def confirm_logout(self,page):
        self.confirm_anonymous_effect(page,"/login")
        if not self.logout_attempted:self.stop("logout result without prior attempt")
        self.logout_confirmed=True

    def _check_identity_post(self,page):
        if self.case==60:
            if page.driver.current_url not in {"https://automationexercise.com/","https://automationexercise.com/login"}:
                self.stop("expected owned positive login route not confirmed")
            self.assert_owned_login_ui(page)
            if not self.login_attempted:self.stop("owned positive login action unconfirmed")
        elif self.case==61:
            if not self.logout_confirmed:self.stop("expected logout not confirmed")
            self.confirm_anonymous_effect(page,"/login")
        elif self.case==62:
            if not self.login_attempted:self.stop("expected negative login action unconfirmed")
            self.confirm_anonymous_effect(page,"/login")
        elif self.case==63:
            if not self.signup_attempted:self.stop("expected duplicate signup action unconfirmed")
            self.confirm_anonymous_effect(page,"/signup")

    def confirm_identity_post(self,page):
        if self.case not in {60,61,62,63}:self.stop("identity result outside exact scope")
        self._check_identity_post(page)
        self.identity_post_confirmed=True

    def _exact_surface(self,page,path):
        self._healthy(page.driver)
        if page.driver.current_url!="https://automationexercise.com"+path:
            self.stop("owned exact authentication route not confirmed")

    def _unique_native_auth(self,page,first,second,button,kind):
        # Read-only actual identity: no form/value alteration.
        valid=page.driver.execute_script("""
          const [a,b,c,kind]=arguments;
          const root=kind==='login'?'.login-form form':'.signup-form form';
          const sels=kind==='login'?['login-email','login-password','login-button']:['signup-name','signup-email','signup-button'];
          const forms=document.querySelectorAll(root),other=document.querySelectorAll(kind==='login'?'.signup-form form':'.login-form form');
          const nodes=[a,b,c];
          return forms.length===1 && other.length===1 && forms[0]!==other[0]
            && nodes.every((n,i)=>{const all=document.querySelectorAll('[data-qa="'+sels[i]+'"]');return all.length===1&&all[0]===n&&n.form===forms[0]&&!!n.getClientRects().length&&!n.matches(':disabled');})
            && c.tagName==='BUTTON' && c.type==='submit';
        """,first,second,button,kind)
        if valid is not True:self.stop("owned unique native auth form/controls not verified")

    def _registration_postcheck(self,page):
        self._exact_surface(page,"/signup")
        self.assert_anonymous_ui(page)
        if any(page.exists(q) for q in ("[data-qa='account-created']","[data-qa='account-deleted']",".shop-menu a[href='/logout']",".shop-menu a[href='/delete_account']")):
            self.stop("unexpected account effect at registration surface")
        if "ENTER ACCOUNT INFORMATION" not in page.text(".login-form").upper():
            self.stop("registration surface marker not confirmed")
        button=page.visible("[data-qa='create-account']")
        # Compare value within browser and return only boolean; no raw credential/value leaves DOM.
        valid=page.driver.execute_script("""
          const [b,email]=arguments, forms=document.querySelectorAll('.login-form form'),
          buttons=document.querySelectorAll('[data-qa="create-account"]'), fields=document.querySelectorAll('[data-qa="email"]');
          return forms.length===1 && buttons.length===1 && buttons[0]===b && b.form===forms[0]
            && b.tagName==='BUTTON' && b.type==='submit' && !b.disabled && !!b.getClientRects().length
            && fields.length===1 && fields[0].form===forms[0] && !!fields[0].getClientRects().length && fields[0].value===email;
        """,button,self.account.email)
        if valid is not True:self.stop("registration surface or synthetic prefill not verified")
        return button

    def _valid_owned_form(self,page,selector,button):
        login=selector=="[data-qa='login-button']"
        self._exact_surface(page,"/login")
        self.assert_anonymous_ui(page)
        kind="login" if login else "signup"
        first=page.visible("[data-qa='login-email']" if login else "[data-qa='signup-name']")
        second=page.visible("[data-qa='login-password']" if login else "[data-qa='signup-email']")
        expectedFirst=self.account.email if login else self.account.name
        expectedSecond=("Wrong-"+self.account.password if self.case==62 else self.account.password) if login else self.account.email
        self._unique_native_auth(page,first,second,button,kind)
        self._exact_surface(page,"/login")
        ev=native_form_evidence(page,first,second,button,first,expectedFirst,expectedSecond,kind)
        # Reuse V15 exact values/form controls: signup requires the same valid-native checks,
        # with its own exact POST route and field types.
        if login:
            valid=verify_native_form(ev,"UI-010","login")
        else:
            adapted=dict(ev)
            if ev.get("action")=="https://automationexercise.com/signup" and ev.get("first_type")=="text" and ev.get("second_type")=="email":
                adapted.update(action="https://automationexercise.com/login",first_type="email",second_type="password")
                valid=verify_native_form(adapted,"UI-010","login")
            else:valid=False
        if not valid:self.stop("owned native synthetic authentication form not verified")

    def observe_registration_surface(self,page):
        """Supplement UI059 evidence without form action or reading any values."""
        import json
        self._exact_surface(page,"/signup")
        if self.case!=59:
            self.stop("registration metadata probe outside own first-stage surface")
        button=self._registration_postcheck(page)
        data=page.driver.execute_script("""
          const b=arguments[0],f=b.form;
          const safe=x=>typeof x==='string' && /^[a-zA-Z0-9_-]{1,60}$/.test(x)?x:(x?'<other>':'');
          const expectedAction=f && f.action==='https://automationexercise.com/signup';
          if(!f)return {associated:false};
          return {associated:true,exact_signup_action:!!expectedAction,method:safe(f.method),
                  target:safe(f.target),noValidate:f.noValidate,submit_type:safe(b.type),
                  formNoValidate:!!b.formNoValidate,
                  controls:Array.from(f.elements).slice(0,40).map(e=>({
                      tag:safe(e.tagName),type:safe(e.type),name:safe(e.name),
                      qa:safe(e.getAttribute('data-qa')),id:safe(e.id),required:!!e.required,
                      disabled:!!e.disabled,associated:e.form===f
                  }))};
        """,button)
        # A diagnostic, not another test verdict. No captured field values or raw DOM.
        print("OWN_REGISTRATION_SURFACE "+json.dumps(data,ensure_ascii=True))
        self.registration_surface_confirmed=True


    def _verify_create(self,page,button):
        self.assert_anonymous_ui(page)
        if urlparse(page.driver.current_url).path!="/signup":
            self.stop("owned create route not confirmed")
        fields={"name":self.account.name,"email":self.account.email,"password":self.account.password,
                "days":self.account.birth_date,"months":self.account.birth_month,"years":self.account.birth_year,
                "first_name":self.account.firstname,"last_name":self.account.lastname,"company":self.account.company,
                "address":self.account.address1,"address2":self.account.address2,"country":self.account.country,
                "state":self.account.state,"city":self.account.city,"zipcode":self.account.zipcode,"mobile_number":self.account.mobile_number}
        ev=page.driver.execute_script("""
          const [b,values]=arguments, f=b.form;
          if(!f)return {valid:false};
          const base=document.querySelector('base[target]');
          const validTargets=[f.target,b.formTarget,base ? base.target : ''].every(t=>!t||t==='_self');
          const expected=Object.entries(values).map(([k,v])=>[f.querySelectorAll('[data-qa="'+k+'"]'),v]);
          const names={first_name:['first_name','firstname'],last_name:['last_name','lastname'],address:['address','address1']};
          const allValues=Object.entries(values).every(([k,v])=>{
              const ns=f.querySelectorAll('[data-qa="'+k+'"]');
              return ns.length===1 && ns[0].form===f && ns[0].value===v && (names[k]||[k]).includes(ns[0].name)
                  && (k==='email' || !ns[0].matches(':disabled'));
          });
          const uniqueNames=new Set(expected.filter(([ns])=>ns.length===1).map(([ns])=>ns[0].name)).size===expected.length;
          const expectedNodes=new Set(expected.filter(([ns])=>ns.length===1).map(([ns])=>ns[0]));
          const other=Array.from(f.elements).filter(e=>!e.matches(':disabled') && e.name && !expectedNodes.has(e));
          const controlsValid=other.every(e=>((e.type==='hidden' && ['csrfmiddlewaretoken','csrf_token','_csrf'].includes(e.name) && !!e.value)
                  || (e.type==='radio' && e.name==='title' && ((e.id==='id_gender1' && e.checked && e.value==='Mr') || (e.id==='id_gender2' && !e.checked)))
                  || (e.type==='checkbox' && ['newsletter','optin'].includes(e.name) && !e.checked)));
          const title=f.querySelectorAll('#id_gender1:checked');
          return {valid:b.tagName==='BUTTON' && b.type==='submit' && !b.disabled && !f.noValidate && !b.formNoValidate
              && !b.hasAttribute('formaction') && !b.hasAttribute('formmethod') && validTargets
              && f.action==='https://automationexercise.com/signup' && f.method==='post'
              && allValues && uniqueNames && controlsValid && title.length===1
              && Array.from(f.elements).every(e=>!e.willValidate || e.validity.valid)};
        """,button,fields)
        if ev.get("valid") is not True:self.stop("owned native create form values/action/controls not confirmed")

    def before_click(self,page,selector,element):
        self._healthy(page.driver)
        if selector in {"[data-qa='signup-button']","[data-qa='login-button']"}:
            self._valid_owned_form(page,selector,element)
        elif selector=="[data-qa='create-account']":
            self._verify_create(page,element)
        elif selector=="#id_gender1":
            self.assert_anonymous_ui(page)
            if urlparse(page.driver.current_url).path!="/signup" or element.get_attribute("type")!="radio":
                self.stop("registration title control not confirmed")
        elif selector=="[data-qa='continue-button']":
            if not self.creation_confirmed:self.stop("continue after unconfirmed own creation withheld")
            # Actual normal link expected to return home; no alternate target.
            self._exact_anchor(page,element,"/")
        elif selector==".shop-menu a[href='/delete_account']":
            self.assert_owned_login_ui(page)
            self._exact_anchor(page,element,"/delete_account")
        elif selector==".shop-menu a[href='/logout']":
            self.assert_owned_login_ui(page)
            self._exact_anchor(page,element,"/logout")
        elif selector==".product-information .cart":
            self._exact_surface(page,"/product_details/1")
            self.assert_owned_login_ui(page)
            ev=page.driver.execute_script("""
              const b=arguments[0],root=b.closest('.product-information');
              const qs=root ? root.querySelectorAll('input#quantity') : [];
              const ps=root ? root.querySelectorAll('input[name=product_id]') : [];
              const controls=document.querySelectorAll(".product-information .cart");
              return {valid:!!root && controls.length===1 && controls[0]===b && root.querySelectorAll('.cart').length===1 && b.tagName==='BUTTON'
                      && b.type==='button' && !b.disabled && !!b.getClientRects().length && (!b.form || b.type==='button') && qs.length===1 && qs[0].value==='2'
                      && ps.length===1 && ps[0].value==='1'};
            """,element)
            if ev.get("valid") is not True:self.stop("owned native add product/quantity not confirmed")
            self.register_cart_add(page.driver.current_url)
            self.own_cart_armed=False
        elif selector=="#product-1 .cart_quantity_delete":
            from pages.cart import Cart
            self._exact_surface(page,"/view_cart")
            self.assert_owned_login_ui(page)
            rows=Cart(page.driver).items()
            if len(rows)!=1 or rows[0].id_!=1:self.stop("owned remove row not uniquely verified")
            from support.native_cart_controls import read_remove_evidence,remove_evidence_valid
            if not remove_evidence_valid(read_remove_evidence(page,element,1),1):
                self.stop("native owned removal control not uniquely associated with owned row/table")
        elif selector==".check_out":
            from pages.cart import Cart
            self.assert_owned_login_ui(page)
            self.guard_cart_proceed(Cart(page.driver).items())
            if not self._exact_anchor(page,element,"/checkout",checkout_probe=True):
                self.refuse_checkout_before_dispatch(page,Cart(page.driver).items())
            self.own_checkout_attempted=True
        elif selector=="#cartModal a[href='/view_cart']":
            self.assert_owned_login_ui(page)
            ev=page.driver.execute_script("""
              const a=arguments[0],root=a.closest('#cartModal');
              return {associated:!!root && root.contains(a) && !!root.getClientRects().length && getComputedStyle(root).visibility==='visible' && document.querySelectorAll('#cartModal').length===1};
            """,element)
            if ev.get("associated") is not True:self.stop("owned view cart modal association not verified")
            self._exact_anchor(page,element,"/view_cart")

    def prepare(self,page):
        self._healthy(page.driver)
        self.assert_anonymous_ui(page)
        if self.case in {60,61,62,63,64,65}:
            self.attempted=True;self.creation_attempted=True
            self._expect(self._call(page.driver,"POST","/api/createAccount",data=self.account.fields()),201)
            self._verify_own(page.driver)
            self.creation_confirmed=True

    def confirm_ui_creation(self,driver):
        if self.case!=66 or not self.creation_attempted or self.creation_confirmed:
            self.stop("unexpected UI creation confirmation")
        self._verify_own(driver)
        self.creation_confirmed=True

    def confirm_ui_deletion_response(self):
        if self.case!=66 or not self.delete_attempted or not self.creation_confirmed:
            self.stop("unexpected UI deletion confirmation")
        self.delete_response_confirmed=True

    def finish(self,page,cart,auth):
        driver=page.driver
        try:
            self._healthy(driver)
            if not self.attempted:
                self.record.confirm_cleaned();self.retired=True
                print("QA_OWN_UI: no mutation attempted; private preflight record retired")
                return
            if self.case==59:
                # A first-stage signup was attempted but no create-account action.
                if self.creation_attempted or not self.registration_surface_confirmed:self.stop("registration postcondition unverified; retain recovery")
                self._verify_absent(driver,postcheck=lambda:self._registration_postcheck(page))
                return
            if self.case==66:
                if not (self.creation_confirmed and self.delete_attempted and self.delete_response_confirmed):
                    self.stop("UI creation/deletion uncertain; no automatic deletion retry")
                self._verify_absent(driver)
                return
            if not self.creation_confirmed or self.delete_attempted:
                self.stop("API-owned creation/deletion not uniquely confirmed")
            if self.case in {60,61,62,63}:
                if not self.identity_post_confirmed:self.stop("identity action postcondition unconfirmed; keep private recovery")
                self._check_identity_post(page)
            if self.own_cart_attempted:
                if self.own_cart_modal_pending or (self.own_checkout_attempted and not self.own_checkout_confirmed):self.stop("owned cart transition unconfirmed; retain recovery")
                self.assert_owned_login_ui(page)
                if self.own_checkout_refused:
                    self._exact_surface(page,"/view_cart")
                    self.guard_cart_proceed(cart.items())
                cart.open()
                self._exact_surface(cart,"/view_cart")
                self.assert_owned_login_ui(cart)
                items=cart.items()
                self.validate_rows(items)
                if {item.id_ for item in items}-{1} or len(items)>1:
                    self.stop("unknown owned cart line; no unknown item removed")
                if items:cart.remove(1)
                self._exact_surface(cart,"/view_cart")
                self.assert_owned_login_ui(cart)
                if cart.items() or not cart.visible("#empty_cart").is_displayed():
                    self.stop("owned cart cleanup not confirmed")
                self._exact_surface(cart,"/view_cart")
                self.assert_owned_login_ui(cart)
                self.own_cart_cleaned=True
            if self.is_logged(page):
                self.assert_owned_login_ui(page)
                auth.logout()
                self.confirm_logout(auth)
            elif self.logout_attempted and not self.logout_confirmed:
                self.stop("owned logout postcondition missing")
            self._verify_own(driver)
            if self.case in {60,61,62,63,64,65}:self.confirm_anonymous_effect(page,"/signup" if self.case==63 else "/login")
            self.delete_attempted=True
            self._expect(self._call(driver,"DELETE","/api/deleteAccount",data=self.account.login_fields(),cleanup=True),200)
            self.delete_response_confirmed=True
            if self.case in {60,61,62,63,64,65}:
                self._verify_absent(driver,postcheck=lambda:self.confirm_anonymous_effect(page,"/signup" if self.case==63 else "/login"))
            else:self._verify_absent(driver)
        finally:
            self.client.close()
