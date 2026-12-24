"""One-time, exact retained UI057 QA guest cart recovery; no new profile or consent.

Runner must independently verify prior normal quit, exact retained profile path and
zero related Chrome processes before launch, and check again after normal quit.
This script never deletes a profile and never reads/copies cookies or storage.
"""
from argparse import ArgumentParser
import os
from pathlib import Path
import stat
import tempfile
from urllib.parse import urlparse

from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from pages.base import Page
from pages.cart import Cart
from pages.consent import QAConsentApproval,ConsentBlocked,normalize_qa_profile
from support.guest_cart import GuestCartSession,GuestCartBlocked
from support.settings import enable_readonly_batch_pacing

EXPECTED_CASE=57
EXPECTED_PRODUCT=1
EXPECTED_QUANTITY=1


class RecoveryHold(RuntimeError):
    """Preserve the exact retained profile if any fact is uncertain."""


class RecoveryConsentBoundary(QAConsentApproval):
    def act_once(self,driver):
        # Even an exact matching prior consent prompt may not be accepted again.
        driver.qa_consent_blocked=True
        raise ConsentBlocked("RECOVERY_HOLD: privacy prompt reappeared; no consent action")


def checked_profile(path,*,temp_root=None):
    """Metadata only; never enumerate or read profile contents."""
    try:
        candidate=Path(path)
        root=Path(temp_root or tempfile.gettempdir()).resolve(strict=True)
        st=candidate.lstat()
        if (not candidate.is_absolute() or candidate.is_symlink() or
                getattr(st,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400) or
                not candidate.is_dir() or not candidate.name.startswith("ae-qa-consent-")):
            raise RecoveryHold("RECOVERY_HOLD: retained QA profile metadata not verified")
        resolved=candidate.resolve(strict=True)
        if resolved.parent!=root or resolved!=candidate:
            raise RecoveryHold("RECOVERY_HOLD: not the canonical retained QA profile inside temp")
        return resolved
    except (OSError,ValueError,TypeError):
        raise RecoveryHold("RECOVERY_HOLD: retained QA profile metadata unavailable") from None


def verified_owned_rows(rows):
    if not rows:return ()
    if len(rows)!=1 or rows[0].id_!=EXPECTED_PRODUCT or rows[0].quantity!=EXPECTED_QUANTITY:
        raise RecoveryHold("RECOVERY_HOLD: row identity or quantity differs from the one attempted owned add")
    return (EXPECTED_PRODUCT,)


def verify_native_recovery_remove(evidence):
    if not (evidence.get("unique_candidate") is True
            and evidence.get("same_element") is True
            and evidence.get("exact_row_in_table") is True
            and evidence.get("anchor") is True
            and evidence.get("no_form_submit") is True
            and evidence.get("visible_enabled") is True
            and evidence.get("product")=="1"
            and evidence.get("href") in {None,"","#"}
            and evidence.get("target") in {"","_self"}
            and evidence.get("base_target") in {"","_self"}):
        raise RecoveryHold("RECOVERY_HOLD: exact unique native owned removal control not verified")


def native_recovery_remove_evidence(page,element):
    evidence=page.driver.execute_script("""
       const a=arguments[0], matches=document.querySelectorAll('#product-1 .cart_quantity_delete');
       const rows=document.querySelectorAll('#product-1'), tables=document.querySelectorAll('#cart_info_table');
       const row=a.closest('tr'),table=a.closest('table'),base=document.querySelector('base[target]');
       const visible=!!(a.getClientRects().length && getComputedStyle(a).visibility==='visible' && getComputedStyle(a).display!=='none');
       return {unique_candidate:matches.length===1,same_element:matches.length===1 && matches[0]===a,
               exact_row_in_table:rows.length===1 && tables.length===1 && row===rows[0] && table===tables[0],
               anchor:a.tagName==='A',no_form_submit:!a.closest('form'),
               visible_enabled:visible && !a.disabled && a.getAttribute('aria-disabled')!=='true',
               product:a.getAttribute('data-product-id'),href:a.getAttribute('href'),
               target:a.getAttribute('target')||'',base_target:base ? base.target||'' : ''};
    """,element)
    # Native Selenium checks also required; a DOM visibility flag alone is insufficient.
    if not (element.is_displayed() and element.is_enabled()):
        raise RecoveryHold("RECOVERY_HOLD: native owned removal element not actionable")
    return evidence


class RecoveryGuest(GuestCartSession):
    def guard_target(self,path):
        if self.blocked or path!="/view_cart":
            self.stop("recovery requires exact cart route")

    def guard_click(self,selector):
        if selector!="#product-1 .cart_quantity_delete":
            self.stop("recovery requires exact sole owned removal")
        super().guard_click(selector)

    def before_click(self,page,selector,element):
        if selector!="#product-1 .cart_quantity_delete":
            self.stop("recovery permits only exact owned removal")
        # Independent exact route, identity, all rows and quantity immediately before
        # normal native click. Parent further verifies association/data-product-id.
        require_exact_cart(page)
        self._anonymous(page)
        if verified_owned_rows(Cart(page.driver).items())!=(EXPECTED_PRODUCT,):
            self.stop("recovery row no longer exactly present")
        super().before_click(page,selector,element)
        # Re-read native identity/association after parent's checks, directly before
        # Page.click dispatches the one ordinary click.
        verify_native_recovery_remove(native_recovery_remove_evidence(page,element))


def require_exact_cart(page):
    page.require_clear_consent()
    url=urlparse(page.driver.current_url)
    approval=getattr(page.driver,"qa_consent_approval",None)
    if not isinstance(approval,RecoveryConsentBoundary) or not approval.exact_practice_origin(page.driver) or (url.path,url.query,url.fragment)!=("/view_cart","",""):
        raise RecoveryHold("RECOVERY_HOLD: exact retained QA profile/cart boundary not verified")


def confirmed_empty(cart,guest):
    require_exact_cart(cart)
    guest._anonymous(cart)
    if verified_owned_rows(cart.items()):
        raise RecoveryHold("RECOVERY_HOLD: expected owned line still present")
    marker=cart.visible("#empty_cart")
    if not marker.is_displayed() or "Cart is empty" not in marker.text:
        raise RecoveryHold("RECOVERY_HOLD: positive empty cart marker missing")


INVITATION_METADATA_SCRIPT="""
const safe=v=>typeof v==='string' && /^[a-zA-Z0-9_#-]{1,60}$/.test(v)?v:(v?'<other>':'');
const controls=Array.from(document.querySelectorAll('.check_out'));
const base=document.querySelector('base[target]');
const shown=e=>!!(e.getClientRects().length && getComputedStyle(e).visibility==='visible' && getComputedStyle(e).display!=='none');
const target=v=>!v?'empty':v==='_self'?'self':'other';
return {count:controls.length,cart_table_count:document.querySelectorAll('#cart_info_table').length,
        do_action_count:document.querySelectorAll('#do_action').length,modal_count:document.querySelectorAll('#checkoutModal').length,
        controls:controls.slice(0,4).map(a=>{
          const raw=a.getAttribute('href');
          let effective='<other>';
          try {const u=new URL(a.href,document.location.href);
            if(u.origin==='https://automationexercise.com' && !u.search && !u.hash &&
               ['/view_cart','/checkout','/login'].includes(u.pathname))effective=u.pathname;
          } catch(e){}
          return {tag:safe(a.tagName),type:safe(a.type),href_category:raw===null?'missing':raw===''?'empty':raw==='#'?'hash':'other',
                  effective_path:effective,toggle:safe(a.getAttribute('data-toggle')),target_modal:safe(a.getAttribute('data-target')),
                  associated_do_action:!!a.closest('#do_action'),closest_form:!!a.closest('form'),
                  has_form_attribute:a.hasAttribute('form'),has_inline_handler:a.hasAttribute('onclick'),
                  window_target:target(a.getAttribute('target')),base_target:target(base ? base.getAttribute('target') : ''),
                  visible:shown(a),disabled:!!a.disabled,aria_disabled:a.getAttribute('aria-disabled')==='true'};
        })};
"""


def observe_invitation_metadata(cart):
    """Optional read-only public control metadata, never click or read values."""
    try:
        require_exact_cart(cart)
        data=cart.driver.execute_script(INVITATION_METADATA_SCRIPT)
        import json
        print("GUEST_INVITATION_RECOVERY_METADATA "+json.dumps(data,ensure_ascii=True))
    except Exception as error:
        # Diagnostic failure never authorizes or replaces recovery; reverify
        # exact origin, anonymous state and original row before native removal.
        print("GUEST_INVITATION_RECOVERY_METADATA: unavailable ("+type(error).__name__+")")


def recover_cart(cart,guest):
    # This is direct navigation to the documented cart page in *same* profile.
    cart.open()
    require_exact_cart(cart)
    guest._anonymous(cart)
    rows=verified_owned_rows(cart.items())
    print("GUEST_RECOVERY: cart rows observed "+("exact-owned-product1-qty1" if rows else "empty"))
    if rows:
        # No invitation click. A metadata-only observation while the exact
        # owned cart exists avoids another add just to diagnose control markup.
        observe_invitation_metadata(cart)
        require_exact_cart(cart)
        guest._anonymous(cart)
        if verified_owned_rows(cart.items())!=(EXPECTED_PRODUCT,):
            raise RecoveryHold("RECOVERY_HOLD: exact original row no longer observed after metadata")
        # Never a second removal; uncertain outcome stops and retains the profile.
        cart.remove(EXPECTED_PRODUCT)
        print("GUEST_RECOVERY: normal native owned removal returned")
    confirmed_empty(cart,guest)
    print("GUEST_RECOVERY: positive anonymous empty cart confirmed")


def run(args):
    if not args.live_recovery or not args.confirm_prior_normal_quit_and_exclusive_profile or args.case!="UI057" or not args.profile_directory:
        raise RecoveryHold("RECOVERY_HOLD: exact recovery scope and independently checked prior normal quit required")
    profile=checked_profile(args.profile_directory)
    enable_readonly_batch_pacing()
    options=webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-background-networking")
    options.add_argument("--disable-component-update")
    options.add_argument("--no-first-run")
    options.add_argument("--user-data-dir="+str(profile))
    if os.getenv("AE_CHROME_BINARY"):options.binary_location=os.environ["AE_CHROME_BINARY"]
    if os.getenv("AE_PROXY_SERVER"):options.add_argument("--proxy-server="+os.environ["AE_PROXY_SERVER"])
    driver_path=os.getenv("AE_CHROMEDRIVER")
    driver=webdriver.Chrome(options=options,service=Service(driver_path) if driver_path else Service())
    empty=False
    try:
        driver.set_page_load_timeout(35)
        if not normalize_qa_profile(driver,profile):
            raise RecoveryHold("RECOVERY_HOLD: exact retained profile has no verified local startup blank; no navigation")
        # Prior consent was verified in the prior runner evidence. Do not mark
        # present consent 'verified' or accept a reappearing prompt under recovery.
        approval=RecoveryConsentBoundary(profile,attempted=True)
        driver.qa_consent_approval=approval
        approval.admit_navigation(driver)
        guest=RecoveryGuest(EXPECTED_CASE,{EXPECTED_PRODUCT},1,{EXPECTED_QUANTITY},False,
                            prepared=True,attempted_ids={EXPECTED_PRODUCT},attempted_quantities={EXPECTED_PRODUCT:EXPECTED_QUANTITY},
                            adds=1,last_attempted_id=EXPECTED_PRODUCT,modal_pending=False)
        driver.qa_guest_cart_session=guest
        recover_cart(Cart(driver),guest)
        empty=True
    finally:
        # Keep the original retained profile under every outcome. The external
        # runner must independently confirm no remaining Chrome processes before
        # retiring this exact directory following success.
        driver.quit()
        print("GUEST_RECOVERY: normal quit returned; profile retained for independent retirement gate")
    if empty:
        print("GUEST_RECOVERY_VERIFIED_EMPTY_AND_QUIT: retire only original exact profile after external process check")


def main(argv=None):
    p=ArgumentParser(description=__doc__)
    p.add_argument("--live-recovery",action="store_true")
    p.add_argument("--confirm-prior-normal-quit-and-exclusive-profile",action="store_true")
    p.add_argument("--case",choices=("UI057",),required=True)
    p.add_argument("--profile-directory",required=True)
    try:run(p.parse_args(argv))
    except RecoveryHold as exc:raise SystemExit(str(exc)) from None
    except Exception as exc:
        # No raw webdriver exception (may contain local path). Keep profile.
        raise SystemExit("RECOVERY_HOLD: "+type(exc).__name__+"; retain original profile") from None

if __name__=="__main__":
    main()
