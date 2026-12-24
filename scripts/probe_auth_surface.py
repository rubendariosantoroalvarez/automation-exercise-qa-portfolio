"""One read-only native auth DOM discovery in an isolated consent QA profile.

This is diagnostic evidence, not a counted product test. Never fills or submits.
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

PROBE_SCRIPT = """
const safe=s=>typeof s==='string' && /^[a-zA-Z0-9_-]{1,60}$/.test(s) ? s : (s ? '<other>' : '');
const actionPath=s=>{
  try {const u=new URL(s,document.location.href);
    return u.origin==='https://automationexercise.com' && !u.search && !u.hash &&
       ['/login','/signup'].includes(u.pathname) ? u.pathname : '<other>';
  } catch(e){return '<unknown>';}
};
const shown=e=>!!(e.getClientRects().length && getComputedStyle(e).visibility==='visible' && getComputedStyle(e).display!=='none');
const formInfo=f=>({action:actionPath(f.action),method:safe(f.method),target:safe(f.target)||'',
    noValidate:f.noValidate, controls:Array.from(f.elements).slice(0,40).map(e=>({
       tag:safe(e.tagName),type:safe(e.type),name:safe(e.name),qa:safe(e.getAttribute('data-qa')),
       visible:shown(e),required:!!e.required,disabled:!!e.disabled,willValidate:!!e.willValidate,
       submit:e.type==='submit',formNoValidate:!!e.formNoValidate,
       effectiveAction:e.type==='submit'?actionPath(e.hasAttribute('formaction')?e.formAction:f.action):'',
       effectiveMethod:e.type==='submit'?safe(e.hasAttribute('formmethod')?e.formMethod:f.method):'',
       effectiveTarget:e.type==='submit'?safe(e.hasAttribute('formtarget')?e.formTarget:f.target):'',
       associated:e.form===f
    }))});
const selectors=['.login-form','.signup-form','.login-form h2','.signup-form h2',
  "[data-qa='login-email']","[data-qa='login-password']","[data-qa='login-button']",
  "[data-qa='signup-name']","[data-qa='signup-email']","[data-qa='signup-button']",
  ".shop-menu a[href='/login']",".shop-menu a[href='/logout']",".shop-menu a[href='/delete_account']"];
const forms=Array.from(document.querySelectorAll('.login-form form,.signup-form form')).slice(0,4);
return {route:location.pathname==='/login'?'/login':'<other>',
  forms:forms.map(formInfo),
  selectors:selectors.map(s=>({selector:s,count:document.querySelectorAll(s).length,
     visible:Array.from(document.querySelectorAll(s)).filter(shown).length}))};
"""

def run(args):
    # No live behavior from default invocation.
    if not (args.live and args.allow_qa_consent):
        raise SystemExit("Require explicit --live and --allow-qa-consent")
    enable_readonly_batch_pacing()
    profile=Path(tempfile.mkdtemp(prefix="ae-qa-consent-")).resolve(strict=True)
    if any(profile.iterdir()):
        raise RuntimeError("Probe profile not independently empty")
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
        if not normalize_qa_profile(driver,profile):
            raise RuntimeError("PROBE_BLOCKED: dedicated local blank not verified")
        approval=QAConsentApproval(profile)
        driver.qa_consent_approval=approval
        approval.admit_navigation(driver)
        page=Page(driver).visit("/")
        page.visit("/login")
        page.require_clear_consent()
        # Bounded visible public heading waits, not a rerun of UI009's assertion.
        page.visible(".login-form h2")
        page.visible(".signup-form h2")
        page.require_clear_consent()
        url=urlparse(driver.current_url)
        if not approval.exact_practice_origin(driver) or (url.path,url.query,url.fragment)!=("/login","",""):
            raise RuntimeError("PROBE_BLOCKED: exact auth route not verified")
        print("AUTH_SURFACE_DIAGNOSTIC "+json.dumps(driver.execute_script(PROBE_SCRIPT),ensure_ascii=True))
        print("AUTH_SURFACE_DIAGNOSTIC: no fill/submit; separate read-only discovery")
    finally:
        driver.quit()
        shutil.rmtree(profile)
        print("AUTH_SURFACE_DIAGNOSTIC: normal quit returned; dedicated temporary profile removed")

def main(argv=None):
    p=ArgumentParser(description=__doc__)
    p.add_argument("--live",action="store_true")
    p.add_argument("--allow-qa-consent",action="store_true")
    run(p.parse_args(argv))

if __name__=="__main__":
    main()
