"""Focused product comparison diagnostics, no site or browser."""
import json
import pytest
from pages.catalog import Listing, verified_detail_href, comparison_diagnostic, enforce_exact_product_match, Detail

pytestmark=pytest.mark.offline


@pytest.mark.parametrize("href",["https://automationexercise.com/product_details/2","https://automationexercise.com:443/product_details/2"])
def test_exact_public_href(href):
    assert verified_detail_href(href,"/product_details/2")


@pytest.mark.parametrize("href",["https://example.invalid/product_details/2","https://automationexercise.com/product_details/20","https://automationexercise.com/product_details/2?x=1","https://automationexercise.com/product_details/2#x","http://automationexercise.com/product_details/2"])
def test_unverified_href_rejected(href):
    assert not verified_detail_href(href,"/product_details/2")


@pytest.mark.parametrize("detail,actual,flags",[
    ({"name":"Men Tshirt extra","price":400},"/product_details/2",(False,True,True)),
    ({"name":"Men Tshirt","price":500},"/product_details/2",(True,False,True)),
    ({"name":"Men Tshirt","price":400},"/product_details/3",(True,True,False)),
])
def test_exact_mismatch_classified_and_not_relaxed(detail,actual,flags,capsys):
    expected=Listing("/product_details/2","Men Tshirt",400)
    with pytest.raises(AssertionError,match="mismatch"):
        enforce_exact_product_match(expected,detail,actual,"visible-detail")
    diag=json.loads(capsys.readouterr().out)
    assert tuple(diag[k] for k in ("name_equal","price_equal","path_equal"))==flags
    assert diag["expected_name"]=="Men Tshirt" and diag["expected_price"]==400


def test_only_selected_bounded_label_and_path_logged():
    expected=Listing("/product_details/2","Product https://example.invalid/long",400)
    d=comparison_diagnostic(expected,{"name":"abc@example.invalid "+"a"*180,"price":400},"/other?secret=1","visible-detail")
    assert len(d["observed_name"])<=120
    assert "example.invalid" not in d["observed_name"]+d["expected_name"]
    assert d["observed_path"]=="<unverified-product-path>"
    assert not d["name_equal"]


def test_exact_equal_comparison_silent(capsys):
    enforce_exact_product_match(Listing("/product_details/2","Men Tshirt",400),{"name":"Men Tshirt","price":400},"/product_details/2","visible-detail")
    assert not capsys.readouterr().out


class FakeNode:
    def __init__(self,text="",href=None,shown=True):
        self.text,self.href,self.shown=text,href,shown
        self.clicks=0
    def get_attribute(self,name):
        assert name=="href";return self.href
    def is_displayed(self):return self.shown
    def is_enabled(self):return True
    def click(self):self.clicks+=1


class FakeCard(FakeNode):
    def __init__(self,link,name="Men Tshirt",price="Rs. 400"):
        super().__init__()
        self.link=link;self.name=FakeNode(name);self.price=FakeNode(price)
    def find_elements(self,*args):return [self.link]
    def find_element(self,by,selector):
        return self.name if selector.endswith(" p") else self.price


def _catalog_with_cards(cards,monkeypatch):
    from pages.catalog import Catalog
    class Driver:
        def find_elements(self,*args): return cards
    obj=Catalog(Driver())
    monkeypatch.setattr(obj,"require_clear_consent",lambda:None)
    monkeypatch.setattr("pages.catalog.pace",lambda:None)
    paths=[]
    monkeypatch.setattr(obj,"wait_path",lambda path:paths.append(path))
    return obj,paths


def test_unique_card_association_and_actual_link(monkeypatch):
    link=FakeNode(href="https://automationexercise.com/product_details/2")
    other=FakeNode(href="https://automationexercise.com/product_details/1")
    catalog,paths=_catalog_with_cards([FakeCard(other),FakeCard(link)],monkeypatch)
    catalog.verified_detail(Listing("/product_details/2","Men Tshirt",400))
    assert link.clicks==1 and other.clicks==0 and paths==["/product_details/2"]


def test_duplicate_card_association_never_clicked(monkeypatch,capsys):
    link=FakeNode(href="https://automationexercise.com/product_details/2")
    other=FakeNode(href="https://automationexercise.com/product_details/2")
    catalog,paths=_catalog_with_cards([FakeCard(other),FakeCard(link)],monkeypatch)
    with pytest.raises(AssertionError,match="uniquely"):
        catalog.verified_detail(Listing("/product_details/2","Men Tshirt",400))
    assert link.clicks==other.clicks==0 and not paths
    assert json.loads(capsys.readouterr().out)["matches"]==2


def test_card_public_value_changed_before_click(monkeypatch,capsys):
    link=FakeNode(href="https://automationexercise.com/product_details/2")
    catalog,paths=_catalog_with_cards([FakeCard(link,name="Men Tshirt update")],monkeypatch)
    with pytest.raises(AssertionError,match="mismatch"):
        catalog.verified_detail(Listing("/product_details/2","Men Tshirt",400))
    assert link.clicks==0 and not paths
    assert json.loads(capsys.readouterr().out)["stage"]=="card-recheck"


def test_detail_wait_requires_displayed_nonempty_name_and_numeric_price(monkeypatch):
    class Driver:
        poll=0
        def find_elements(self,by,selector):
            if selector.endswith(" h2"):
                return [FakeNode("hidden text",shown=False)] if self.poll==0 else [FakeNode("Men Tshirt")]
            return [FakeNode("loading")] if self.poll==0 else [FakeNode("Rs. 400")]
    d=Driver();obj=Detail(d)
    monkeypatch.setattr(obj,"visible",lambda *_:None)
    monkeypatch.setattr(obj,"guarded",lambda fn:fn)
    class Wait:
        def until(self,fn):
            assert fn(d) is False
            d.poll+=1
            return fn(d)
    obj.wait=Wait()
    assert obj.observed_identity()=={"name":"Men Tshirt","price":400}
