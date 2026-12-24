"""One future read-only inspection of static product/cart-modal markup, no add.

Run only after prior UI051 pending cleanup is independently verified retired and
new read-only diagnostic explicitly authorized. No cart state mutation.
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
from pages.consent import QAConsentApproval,normalize_qa_profile
from support.settings import enable_readonly_batch_pacing
from support.stateful_global import require_global_stateful_clearance,GlobalStatefulHold

PROBE_SCRIPT="""
const safe=v=>typeof v==='string' && /^[a-zA-Z0-9_-]{1,60}$/.test(v) ? v : (v ? '<other>' : '');
const visible=e=>!!(e.getClientRects().length && getComputedStyle(e).visibility==='visible' && getComputedStyle(e).display!=='none');
const controls=Array.from(document.querySelectorAll('#cartModal button.close-modal'));
return {modals:document.querySelectorAll('#cartModal').length, close_count:controls.length,
    close_controls:controls.slice(0,4).map(b=>({
        tag:safe(b.tagName),type:safe(b.type),type_attribute:safe(b.getAttribute('type')),
        disabled:!!b.disabled,has_form:!!b.form,modal_associated:!!b.closest('#cartModal'),
        data_dismiss:safe(b.getAttribute('data-dismiss')),data_bs_dismiss:safe(b.getAttribute('data-bs-dismiss')),
        has_inline_handler:b.hasAttribute('onclick'),visible:visible(b)
    }))};
"""

def run(args):
    if not (args.live and args.allow_qa_consent and args.confirm_prior_stateful_recovery):
        raise SystemExit("Require explicit live/read-only QA consent and confirmed prior recovery")
    # Same external attestation and all known copy/profile metadata gate as fresh stateful runs.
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
    try:
        driver.set_page_load_timeout(35)
        if not normalize_qa_profile(driver,profile):raise RuntimeError("PROBE_BLOCKED: dedicated local blank not verified")
        approval=QAConsentApproval(profile);driver.qa_consent_approval=approval;approval.admit_navigation(driver)
        page=Page(driver).visit("/")
        page.visit("/product_details/1")
        page.visible(".product-information")
        page.require_clear_consent()
        url=urlparse(driver.current_url)
        if not approval.exact_practice_origin(driver) or (url.path,url.query,url.fragment)!=("/product_details/1","",""):
            raise RuntimeError("PROBE_BLOCKED: exact product route not confirmed")
        print("CART_MODAL_DIAGNOSTIC "+json.dumps(driver.execute_script(PROBE_SCRIPT),ensure_ascii=True))
        print("CART_MODAL_DIAGNOSTIC: static markup only; no add, no modal click, no cart effect")
    finally:
        driver.quit()
        shutil.rmtree(profile)
        print("CART_MODAL_DIAGNOSTIC: normal quit returned; dedicated temporary profile removed")

def main(argv=None):
    p=ArgumentParser(description=__doc__)
    p.add_argument("--live",action="store_true")
    p.add_argument("--allow-qa-consent",action="store_true")
    p.add_argument("--confirm-prior-stateful-recovery",action="store_true")
    run(p.parse_args(argv))
if __name__=="__main__":main()
