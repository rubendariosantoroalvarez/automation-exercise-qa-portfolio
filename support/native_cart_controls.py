"""Read-only native cart control evidence shared by isolated UI scopes."""

def remove_evidence_valid(evidence,item):
    return bool(evidence.get("unique_candidate") is True
                and evidence.get("same_element") is True
                and evidence.get("exact_row_in_table") is True
                and evidence.get("anchor") is True
                and evidence.get("no_form_submit") is True
                and evidence.get("visible_enabled") is True
                and evidence.get("product")==str(item)
                and evidence.get("href") in {None,"","#"}
                and evidence.get("target") in {"","_self"}
                and evidence.get("base_target") in {"","_self"})


def read_remove_evidence(page,element,item):
    if type(item) is not int or item<1:raise ValueError("Invalid owned product id")
    evidence=page.driver.execute_script("""
       const [a,item]=arguments, rowId='product-'+item;
       const matches=document.querySelectorAll('#'+rowId+' .cart_quantity_delete');
       const rows=document.querySelectorAll('#'+rowId), tables=document.querySelectorAll('#cart_info_table');
       const row=a.closest('tr'),table=a.closest('table'),base=document.querySelector('base[target]');
       const visible=!!(a.getClientRects().length && getComputedStyle(a).visibility==='visible' && getComputedStyle(a).display!=='none');
       return {unique_candidate:matches.length===1,same_element:matches.length===1 && matches[0]===a,
               exact_row_in_table:rows.length===1 && tables.length===1 && row===rows[0] && table===tables[0],
               anchor:a.tagName==='A',no_form_submit:!a.closest('form'),
               visible_enabled:visible && !a.disabled && a.getAttribute('aria-disabled')!=='true',
               product:a.getAttribute('data-product-id'),href:a.getAttribute('href'),
               target:a.getAttribute('target')||'',base_target:base ? base.target||'' : ''};
    """,element,item)
    if not (element.is_displayed() and element.is_enabled()):
        evidence["visible_enabled"]=False
    return evidence
