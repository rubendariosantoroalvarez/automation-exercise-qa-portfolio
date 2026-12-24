"""One bounded guest-cart diagnostic: own add, observe modal, verified View Cart and remove.

No click of the disputed close control, no checkout, no account, no test verdict.
If the one owned line cannot be retired positively, keep only the exact temporary
QA profile and stop every stateful lane. Requires already confirmed prior cleanup.
"""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from pages.base import Page
from pages.cart import Cart
from pages.catalog import Detail
from pages.consent import QAConsentApproval,normalize_qa_profile
from support.guest_cart import GuestCartSession
from support.stateful_global import require_global_stateful_clearance,GlobalStatefulHold
from support.settings import enable_readonly_batch_pacing
from scripts.probe_cart_modal_surface import PROBE_SCRIPT


class ModalDiagnosticGuest(GuestCartSession):
    def guard_target(self,path):
        if path not in {"/","/view_cart","/product_details/1"}:
            self.stop("modal diagnostic destination outside owned product/cart")
        super().guard_target(path)

    def guard_click(self,selector):
        if selector not in {".product-information .cart","#cartModal a[href='/view_cart']","#product-1 .cart_quantity_delete"}:
            self.stop("modal diagnostic does not click close, account or order")
        super().guard_click(selector)


def exact_owned_line(rows):
    if len(rows)!=1 or rows[0].id_!=1 or rows[0].quantity!=1:
        raise ValueError("Modal diagnostic own line not exactly ID1 qty1")
    return rows[0]


def run(args):
    if not (args.live and args.allow_qa_consent and args.confirm_prior_stateful_recovery):
        raise SystemExit("Require explicit live QA consent and confirmed prior recovery")
    try:require_global_stateful_clearance()
    except GlobalStatefulHold as error:raise SystemExit(str(error)) from None
    enable_readonly_batch_pacing()
    profile=Path(tempfile.mkdtemp(prefix="ae-qa-consent-")).resolve(strict=True)
    if any(profile.iterdir()):raise RuntimeError("Probe profile not independently empty")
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
    guest=None
    try:
        driver.set_page_load_timeout(35)
        if not normalize_qa_profile(driver,profile):raise RuntimeError("Dedicated local blank not verified")
        approval=QAConsentApproval(profile);driver.qa_consent_approval=approval;approval.admit_navigation(driver)
        Page(driver).visit("/")
        # Max one add of ID1 qty1, independent diagnostic, not UI051 retry.
        guest=ModalDiagnosticGuest(51,{1},1,{1},False)
        driver.qa_guest_cart_session=guest
        cart=Cart(driver);guest.prepare(cart)
        detail=Detail(driver).open(1).quantity(1).add()
        detail.require_clear_consent()
        guest._anonymous(detail)
        url=urlparse(driver.current_url)
        if not approval.exact_practice_origin(driver) or (url.path,url.query,url.fragment)!=("/product_details/1","",""):
            guest.stop("modal diagnostic exact product route not confirmed")
        metadata=driver.execute_script(PROBE_SCRIPT)
        controls=driver.find_elements(*detail.css("#cartModal button.close-modal"))
        metadata["selenium_displayed_count"]=sum(c.is_displayed() for c in controls)
        metadata["selenium_enabled_count"]=sum(c.is_enabled() for c in controls)
        print("CART_MODAL_DIAGNOSTIC "+json.dumps(metadata,ensure_ascii=True))
        # Never the disputed close control. Verified native normal View Cart,
        # exact owned row, one verified native removal and positive empty state.
        detail.view_cart()
        guest._anonymous(cart)
        url=urlparse(driver.current_url)
        if (url.path,url.query,url.fragment)!=("/view_cart","",""):
            guest.stop("modal diagnostic exact cart route not confirmed")
        exact_owned_line(cart.items())
        cart.remove(1)
        guest._anonymous(cart)
        if cart.items() or "Cart is empty" not in cart.text("#empty_cart"):
            guest.stop("modal diagnostic positive empty cart not confirmed")
        guest.cleanup_confirmed=True
        print("MODAL_DIAGNOSTIC: own ID1 qty1 removed; positive anonymous empty cart confirmed; no close action")
    finally:
        driver.quit()
        if guest is not None and guest.pending:
            raise RuntimeError("MODAL_DIAGNOSTIC_HOLD: exact original profile retained; owned cleanup uncertain")
        shutil.rmtree(profile)
        print("MODAL_DIAGNOSTIC: normal quit returned; dedicated temporary profile removed")

def main(argv=None):
    p=ArgumentParser(description=__doc__)
    p.add_argument("--live",action="store_true")
    p.add_argument("--allow-qa-consent",action="store_true")
    p.add_argument("--confirm-prior-stateful-recovery",action="store_true")
    try:run(p.parse_args(argv))
    except SystemExit:raise
    except Exception as exc:raise SystemExit("MODAL_DIAGNOSTIC_HOLD: "+type(exc).__name__+"; no automatic retry") from None

if __name__=="__main__":main()
