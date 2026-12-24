"""API-001..018: operaciones documentadas y límites derivados, sin alta."""
import json
from dataclasses import asdict
import pytest
from api.client import assert_contract, assert_products
from api.pytest_helpers import request_or_skip as call
from api.search_oracle import assess_documented_search

pytestmark = [pytest.mark.api,pytest.mark.live]

def test_api_001_products_catalog(api_client):
    result=call(api_client,"GET","/api/productsList")
    assert_contract(result,200)
    rows=assert_products(result)
    assert rows and len({p["id"] for p in rows})==len(rows)

def test_api_002_products_unsupported_post(api_client):
    result=call(api_client,"POST","/api/productsList")
    assert_contract(result,405)
    assert "not supported" in result.payload["message"].lower()

def test_api_003_brands_catalog(api_client):
    result=call(api_client,"GET","/api/brandsList")
    assert_contract(result,200)
    rows=result.payload["brands"]
    assert isinstance(rows,list) and rows
    assert all(isinstance(p["id"],int) and p["id"]>0 and p["brand"].strip() for p in rows)
    assert len({p["id"] for p in rows})==len(rows)

def test_api_004_brands_unsupported_put(api_client):
    result=call(api_client,"PUT","/api/brandsList")
    assert_contract(result,405)
    assert "not supported" in result.payload["message"].lower()

@pytest.mark.parametrize("term",["top","tshirt","jean"],ids=["API-005-top","API-006-tshirt","API-007-jean"])
def test_documented_search_terms(api_client,term):
    result=call(api_client,"POST","/api/searchProduct",data={"search_product":term})
    observation=assess_documented_search(result,term)
    print(json.dumps({"search_term":term,"criterion":"exploratory_literal_name",**asdict(observation)}))

def test_api_008_search_missing_parameter(api_client):
    result=call(api_client,"POST","/api/searchProduct",data={})
    assert_contract(result,400)
    assert "search_product" in result.payload["message"]

def test_api_009_search_nonexistent_product(api_client):
    result=call(api_client,"POST","/api/searchProduct",data={"search_product":"qa_nonexistent_7f1e2c"})
    assert_contract(result,200)
    assert assert_products(result)==[]

def test_api_010_search_empty_parameter_exploratory(api_client):
    result=call(api_client,"POST","/api/searchProduct",data={"search_product":""})
    assert result.code in {200,400}
    assert_contract(result,result.code)
    if result.code==200:
        assert_products(result)
    else:
        assert isinstance(result.payload["message"],str) and result.payload["message"]

def test_api_011_login_missing_email(api_client):
    result=call(api_client,"POST","/api/verifyLogin",data={"password":"synthetic"})
    assert_contract(result,400)
    assert "missing" in result.payload["message"].lower()

def test_api_012_login_missing_password(api_client,nonexistent_email):
    result=call(api_client,"POST","/api/verifyLogin",data={"email":nonexistent_email})
    assert_contract(result,400)
    assert "missing" in result.payload["message"].lower()

def test_api_013_login_missing_both(api_client):
    result=call(api_client,"POST","/api/verifyLogin",data={})
    assert_contract(result,400)
    assert "missing" in result.payload["message"].lower()

def test_api_014_login_unknown_user(api_client,nonexistent_email):
    result=call(api_client,"POST","/api/verifyLogin",
                data={"email":nonexistent_email,"password":"synthetic"})
    assert_contract(result,404)
    assert "not found" in result.payload["message"].lower()

def test_api_015_login_unsupported_delete(api_client):
    result=call(api_client,"DELETE","/api/verifyLogin")
    assert_contract(result,405)
    assert "not supported" in result.payload["message"].lower()

@pytest.mark.parametrize("email,pwd",[("","synthetic"),("synthetic@example.invalid","")],
                         ids=["API-016-empty-email","API-017-empty-password"])
def test_login_empty_value_exploratory(api_client,email,pwd):
    result=call(api_client,"POST","/api/verifyLogin",data={"email":email,"password":pwd})
    assert result.code in {400,404}
    assert_contract(result,result.code)
    assert isinstance(result.payload["message"],str) and result.payload["message"]

def test_api_018_detail_unknown_email_exploratory(api_client,nonexistent_email):
    result=call(api_client,"GET","/api/getUserDetailByEmail",params={"email":nonexistent_email})
    assert result.code in {400,404}
    assert_contract(result,result.code)
    assert "user" not in result.payload or not result.payload["user"]
