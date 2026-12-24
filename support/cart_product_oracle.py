"""UI051 criterion revision: semantic whitespace only, exact ID and money/quantity."""
import json
from pages.catalog import _safe_public_name


def semantic_name(name):
    """Collapse whitespace runs; retain all tokens and case, no suffix stripping."""
    return " ".join(name.split())


def enforce_ui051_cart_line(item,expected,*,expected_id,expected_qty):
    expected_total=expected["price"]*expected_qty
    expected_name=expected["name"]
    observed_name=item.name
    semantic_equal=bool(semantic_name(expected_name) and semantic_name(expected_name)==semantic_name(observed_name))
    # Owner explicitly authorizes this one criterion revision for product ID2 only.
    label_equal=semantic_equal if expected_id==2 else bool(expected_name and expected_name==observed_name)
    fields={"product_id_expected":expected_id,"product_id_observed":item.id_,
            "expected_name":_safe_public_name(expected_name),"observed_name":_safe_public_name(observed_name),
            "strict_name_equal":expected_name==observed_name,"semantic_whitespace_name_equal":semantic_equal,
            "whitespace_equivalence_authorized_for_id2":expected_id==2,
            "expected_unit_price":expected["price"],"observed_unit_price":item.price,
            "expected_quantity":expected_qty,"observed_quantity":item.quantity,
            "expected_total":expected_total,"observed_total":item.total}
    equal=label_equal and item.id_==expected_id and item.price==expected["price"] and item.quantity==expected_qty and item.total==expected_total
    if not equal:
        print("UI051_SEMANTIC_ORACLE_MISMATCH "+json.dumps(fields,ensure_ascii=True))
        raise AssertionError("Cart identity, unit price, quantity or total differs under full whitespace semantic criterion")
    # Keep raw discrepancy visible; not equivalent to exact typography.
    if expected_id==2 and expected_name!=observed_name:
        print("UI051_STRICT_PRESENTATION_DIFFERENCE "+json.dumps(fields,ensure_ascii=True))
