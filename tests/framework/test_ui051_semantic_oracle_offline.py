"""Only UI051 semantic whitespace criterion, exact product and money; no site."""
from types import SimpleNamespace
import pytest
from support.cart_product_oracle import enforce_ui051_cart_line,semantic_name
pytestmark=pytest.mark.offline

EXPECTED={"name":"Men  Tshirt","price":400}
def item(**changes):
    return SimpleNamespace(**(dict(id_=2,name="Men Tshirt",price=400,quantity=2,total=800)|changes))

def test_same_full_label_whitespace_difference_warned(capsys):
    enforce_ui051_cart_line(item(),EXPECTED,expected_id=2,expected_qty=2)
    result=capsys.readouterr().out
    assert "UI051_STRICT_PRESENTATION_DIFFERENCE" in result and '"strict_name_equal": false' in result

def test_exact_label_no_warning(capsys):
    enforce_ui051_cart_line(item(name="Men  Tshirt"),EXPECTED,expected_id=2,expected_qty=2)
    assert not capsys.readouterr().out

@pytest.mark.parametrize("changes",[
    dict(name="Men TshirtMen's T-Shirts"),dict(name="men Tshirt"),dict(name="Men"),dict(name=""),
    dict(id_=3),dict(price=399),dict(quantity=1),dict(total=799)])
def test_oracle_retains_tokens_case_id_and_exact_numbers(changes):
    with pytest.raises(AssertionError):enforce_ui051_cart_line(item(**changes),EXPECTED,expected_id=2,expected_qty=2)

def test_only_whitespace_runs_collapsed():
    assert semantic_name("Men\u00a0  Tshirt")=="Men Tshirt"
    assert semantic_name("Men TshirtMen's T-Shirts")!="Men Tshirt"

def test_id1_requires_original_exact_name_even_if_whitespace_semantics_equal():
    first={"name":"Blue Top","price":500}
    wrong=item(id_=1,name="Blue  Top",price=500,quantity=1,total=500)
    with pytest.raises(AssertionError):enforce_ui051_cart_line(wrong,first,expected_id=1,expected_qty=1)
    exact=item(id_=1,name="Blue Top",price=500,quantity=1,total=500)
    enforce_ui051_cart_line(exact,first,expected_id=1,expected_qty=1)
