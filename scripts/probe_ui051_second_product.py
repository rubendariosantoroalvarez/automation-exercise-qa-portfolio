"""One separate UI051 second-product diagnostic; preserve historical verdict.

Uses the same two known owned adds and original exact tuple oracle. No account,
payment, hidden values or DOM manipulation. Diagnostic result never changes the
original UI051 FAIL; scoped cleanup or retain original QA profile on uncertainty.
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
from pages.catalog import Detail,price_value,_safe_public_name
from pages.consent import QAConsentApproval,normalize_qa_profile
from support.guest_cart import GuestCartSession
from support.stateful_global import require_global_stateful_clearance,GlobalStatefulHold
from support.settings import enable_readonly_batch_pacing


class SecondProductDiagnosticGuest(GuestCartSession):
    """Fixed original UI051 sequence only; no generic guest case selection."""
    def guard_target(self,path):
        if path not in {"/","/product_details/1","/product_details/2","/view_cart"}:
            self.stop("second-product diagnostic route outside exact own sequence")
        super().guard_target(path)

    def guard_click(self,selector):
        if selector not in {".product-information .cart","#cartModal button.close-modal",
                            "#cartModal a[href='/view_cart']","#product-1 .cart_quantity_delete",
                            "#product-2 .cart_quantity_delete"}:
            self.stop("second-product diagnostic action outside exact own sequence")
        super().guard_click(selector)


def safe_numeric(text):
    """Same original price parser; unknown is explicit rather than inferred."""
    try:return price_value(text)
    except (ValueError,TypeError,AttributeError):return None


def comparison(expected,actual,*,expected_id,expected_qty,route):
    """Only public expected/observed data and exact original equality flags."""
    expected_total=expected["price"]*expected_qty
    actual_name=actual.get("name")
    observed_price=actual.get("price")
    observed_qty=actual.get("quantity")
    observed_total=actual.get("total")
    return {"product_id":expected_id,"detail_route":f"/product_details/{expected_id}",
            "cart_route":route if route=="/view_cart" else "<unverified-cart-route>",
            "expected_name":_safe_public_name(expected["name"]),
            "observed_name":_safe_public_name(actual_name) if isinstance(actual_name,str) else None,
            "expected_unit_price":expected["price"],
            "expected_unit_price_text":_safe_public_name(expected["price_text"]) if isinstance(expected.get("price_text"),str) else None,
            "observed_unit_price":observed_price if type(observed_price) is int else None,
            "observed_unit_price_text":_safe_public_name(actual["price_text"]) if isinstance(actual.get("price_text"),str) else None,
            "expected_quantity":expected_qty,
            "observed_quantity":observed_qty if type(observed_qty) is int else None,
            "observed_quantity_text":_safe_public_name(actual["quantity_text"]) if isinstance(actual.get("quantity_text"),str) else None,
            "expected_total":expected_total,
            "observed_total":observed_total if type(observed_total) is int else None,
            "observed_total_text":_safe_public_name(actual["total_text"]) if isinstance(actual.get("total_text"),str) else None,
            "name_equal":actual_name==expected["name"] if isinstance(actual_name,str) else None,
            "unit_price_equal":observed_price==expected["price"] if type(observed_price) is int else None,
            "quantity_equal":observed_qty==expected_qty if type(observed_qty) is int else None,
            "total_equal":observed_total==expected_total if type(observed_total) is int else None,
            "observed_total_matches_observed_unit_times_qty":bool(observed_total==observed_price*observed_qty)
              if all(type(x) is int for x in (observed_price,observed_qty,observed_total)) else None}


def exact_public_route(page,path):
    page.require_clear_consent()
    u=urlparse(page.driver.current_url)
    if (u.scheme!="https" or u.hostname!="automationexercise.com" or u.port not in {None,443}
            or u.username or u.password or (u.path,u.query,u.fragment)!=(path,"","")):
        raise RuntimeError("Diagnostic exact public route not confirmed")


def name_structure(page,selector,product):
    """Read-only structural observations; not an alternative name oracle."""
    nodes=page.driver.find_elements(*page.css(selector))
    if len(nodes)!=1 or not nodes[0].is_displayed():return {"available":False}
    node=nodes[0]
    info=page.driver.execute_script("""
       const e=arguments[0];
       const visible=x=>!!(x.getClientRects().length && getComputedStyle(x).visibility==='visible' && getComputedStyle(x).display!=='none');
       const children=Array.from(e.children).filter(visible);
       const anchors=Array.from(e.querySelectorAll('a')).filter(visible);
       return {visible_child_count:children.length,visible_anchor_count:anchors.length,
           direct_text_node_count:Array.from(e.childNodes).filter(n=>n.nodeType===3 && n.nodeValue.trim()).length,
           visible_child_tags:children.slice(0,8).map(x=>x.tagName)};
    """,node)
    links=[a for a in node.find_elements(*page.css("a")) if a.is_displayed()]
    observed=[]
    for a in links[:4]:
        href=urlparse(a.get_attribute("href") or "")
        path=f"/product_details/{product}"
        observed.append({"displayed_text":_safe_public_name(a.text.strip()),
                         "exact_product_link":href.scheme=="https" and href.hostname=="automationexercise.com"
                         and href.path==path and not href.query and not href.fragment})
    return {"available":True,**info,"visible_anchors":observed}


def raw_cart_row(page,product):
    """Read actual visible columns or explicit unknown before strict POM read."""
    rows=page.driver.find_elements(*page.css(f"#product-{product}"))
    if len(rows)!=1 or not rows[0].is_displayed():
        return dict(name=None,price=None,quantity=None,total=None)
    row=rows[0]
    def field(selector):
        elems=row.find_elements(*page.css(selector))
        return elems[0].text.strip() if len(elems)==1 and elems[0].is_displayed() else None
    price_text=field(".cart_price");quantity_text=field(".cart_quantity");total_text=field(".cart_total_price")
    return dict(name=field(".cart_description h4"),
                price=safe_numeric(price_text),price_text=price_text,
                quantity=safe_numeric(quantity_text),quantity_text=quantity_text,
                total=safe_numeric(total_text),total_text=total_text)


def run(args):
    if not (args.live and args.allow_qa_consent and args.confirm_prior_stateful_recovery):
        raise SystemExit("Require explicit live QA consent and confirmed prior recovery")
    try:require_global_stateful_clearance()
    except GlobalStatefulHold as error:raise SystemExit(str(error)) from None
    enable_readonly_batch_pacing()
    profile=Path(tempfile.mkdtemp(prefix="ae-qa-consent-")).resolve(strict=True)
    if any(profile.iterdir()):raise RuntimeError("Diagnostic profile not independently empty")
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
        guest=SecondProductDiagnosticGuest(51,{1,2},2,{1,2},False)
        driver.qa_guest_cart_session=guest
        cart=Cart(driver);guest.prepare(cart)
        first=Detail(driver).open(1);a=first.details()
        a["price_text"]=first.text(".product-information span span")
        first.quantity(1).add().continue_shopping()
        second=Detail(driver).open(2);b=second.details()
        b["price_text"]=second.text(".product-information span span")
        exact_public_route(second,"/product_details/2")
        detail_structure=name_structure(second,".product-information h2",2)
        second.quantity(2).add().view_cart()
        cart.wait_item(2);exact_public_route(cart,"/view_cart");guest._anonymous(cart)
        raw2=raw_cart_row(cart,2)
        structure2=name_structure(cart,"#product-2 .cart_description h4",2)
        report2=comparison(b,raw2,expected_id=2,expected_qty=2,route="/view_cart")
        print("UI051_SECOND_PRODUCT_DIAGNOSTIC "+json.dumps(report2,ensure_ascii=True))
        print("UI051_PUBLIC_NAME_STRUCTURE "+json.dumps({"detail":detail_structure,"cart":structure2},ensure_ascii=True))
        raw1=raw_cart_row(cart,1)
        print("UI051_FIRST_PRODUCT_CONTROL "+json.dumps(comparison(a,raw1,expected_id=1,expected_qty=1,route="/view_cart"),ensure_ascii=True))
        # Never reinterpret unavailable ownership/price/value as a pass. Existing
        # exact POM validation and original UI051 tuple assertions remain intact.
        if any(raw2[k] is None for k in ("name","price","quantity","total")):
            guest.stop("second product column unavailable; diagnostic unknown, preserve pending")
        items={x.id_:x for x in cart.items()}
        assert set(items)=={1,2},"Original UI051 owned product set mismatch"
        assert (items[1].name,items[1].total)==(a["name"],a["price"]),"Original UI051 first tuple mismatch"
        assert (items[2].name,items[2].total)==(b["name"],2*b["price"]),"Original UI051 second tuple mismatch reproduced"
        print("UI051_DIAGNOSTIC_ORACLE_OBSERVED: exact original comparisons satisfied in this diagnostic only; historic FAIL unchanged")
    finally:
        try:
            if guest is not None:guest.finish(Cart(driver))
        finally:
            driver.quit()
            if guest is not None and guest.pending:
                raise RuntimeError("DIAGNOSTIC_HOLD: owned cart cleanup uncertain; exact QA profile retained")
            shutil.rmtree(profile)
            print("UI051_DIAGNOSTIC: normal quit returned; dedicated temporary profile removed")


def main(argv=None):
    p=ArgumentParser(description=__doc__)
    p.add_argument("--live",action="store_true")
    p.add_argument("--allow-qa-consent",action="store_true")
    p.add_argument("--confirm-prior-stateful-recovery",action="store_true")
    try:run(p.parse_args(argv))
    except SystemExit:raise
    except AssertionError as exc:
        known={"Original UI051 owned product set mismatch","Original UI051 first tuple mismatch","Original UI051 second tuple mismatch reproduced"}
        reason=str(exc) if str(exc) in known else "assertion not satisfied"
        raise SystemExit("UI051_DIAGNOSTIC_OUTCOME: "+reason+"; historic test verdict unchanged; no automatic retry") from None
    except Exception as exc:
        # Keep actual public diagnostic emitted earlier, no raw driver path or private values.
        raise SystemExit("UI051_DIAGNOSTIC_OUTCOME: "+type(exc).__name__+"; historic test verdict unchanged; no automatic retry") from None

if __name__=="__main__":main()
