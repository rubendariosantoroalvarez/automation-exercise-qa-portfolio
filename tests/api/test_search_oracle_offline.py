"""Offline regression for the corrected search oracle; no site calls."""
import pytest
from api.client import ApiResult
from api.search_oracle import assess_documented_search, SearchObservation

pytestmark = [pytest.mark.api, pytest.mark.offline]


def product(id_:int,name:str):
    # Synthetic examples deliberately do not model actual site responses.
    return {"id":id_,"name":name,"price":"Rs. 10","brand":"Synthetic","category":{"example":"Synthetic"}}


def response(rows,*,http=200,business=200):
    return ApiResult(http,{"responseCode":business,"products":rows},1)


def test_literal_name_observation_preserves_matches():
    assert assess_documented_search(response([product(1,"Top"),product(2,"Top example")]),"top")==SearchObservation(2,2,0)


def test_mixed_names_are_recorded_not_mislabeled_as_contract_failure():
    rows=[product(1,"Top"),product(2,"Synthetic item")]
    assert assess_documented_search(response(rows),"top")==SearchObservation(2,1,1)


@pytest.mark.parametrize("rows,match",[
    pytest.param([], "non-empty",id="empty"),
    pytest.param([product(1,"Top"),product(1,"Other")],"duplicate",id="duplicate"),
    pytest.param([product(True,"Top")],"integer",id="bool-id"),
    pytest.param([{"id":1,"name":""}],None,id="incomplete-schema"),
])
def test_bad_result_contract_still_rejected(rows,match):
    with pytest.raises((AssertionError,KeyError),match=match):
        assess_documented_search(response(rows),"top")


def test_wrong_business_status_still_rejected():
    with pytest.raises(AssertionError,match="responseCode"):
        assess_documented_search(response([product(1,"Top")],business=400),"top")
