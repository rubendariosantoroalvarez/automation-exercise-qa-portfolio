"""Public search label comparison: local, no site or browser."""
import json
import pytest
from pages.catalog import Listing, enforce_search_exact, enforce_search_empty, search_result_diagnostic

pytestmark=pytest.mark.offline


def test_exact_casefold_preserved(capsys):
    enforce_search_exact("Blue Top",[Listing("/product_details/1","BLUE TOP",500)])
    assert not capsys.readouterr().out


def test_augmented_label_is_not_made_a_pass(capsys):
    with pytest.raises(AssertionError,match="exact membership"):
        enforce_search_exact("Men Tshirt",[Listing("/product_details/2","Men TshirtOther words",400)])
    diag=json.loads(capsys.readouterr().out)
    assert diag["exact_matches"]==0 and diag["result_count"]==1
    assert diag["observed"]==[{"path":"/product_details/2","name":"Men TshirtOther words"}]


def test_bounded_observation_has_total_count():
    rows=[Listing(f"/product_details/{i+1}","A product",400) for i in range(20)]
    d=search_result_diagnostic("Different",rows,limit=99)
    assert d["result_count"]==20 and len(d["observed"])==8 and d["exact_matches"]==0


def test_empty_result_oracle_preserved(capsys):
    enforce_search_empty([])
    assert not capsys.readouterr().out
    with pytest.raises(AssertionError,match="nonempty"):
        enforce_search_empty([Listing("/product_details/1","Blue Top",500)])
    d=json.loads(capsys.readouterr().out)
    assert d["criterion"]=="empty_results" and d["expected_name"] is None


def test_unverified_paths_and_identifiers_redacted():
    d=search_result_diagnostic("Expected",[
        Listing("/product_details/1?secret=1","name@example.invalid https://example.invalid/x",1)])
    assert d["observed"][0]["path"]=="<unverified-product-path>"
    assert "example.invalid" not in d["observed"][0]["name"]
