"""Operaciones únicamente sobre la cuenta sintética propia de una corrida."""
import pytest
from api.client import assert_contract
from api.pytest_helpers import request_or_skip as call
from support.owned_api_cleanup import verify_absent

pytestmark = [pytest.mark.api,pytest.mark.live,pytest.mark.write]

def test_api_019_create_fixture(own_account):
    assert_contract(own_account["create"],201)
    assert "created" in own_account["create"].payload["message"].lower()

def test_api_020_verify_login_valid(api_client,own_account):
    result=call(api_client,"POST","/api/verifyLogin",data=own_account["credentials"])
    assert_contract(result,200)
    assert "exists" in result.payload["message"].lower()

def test_api_021_verify_login_wrong_password_owned(api_client,own_account):
    result=call(api_client,"POST","/api/verifyLogin",
                data={**own_account["credentials"],"password":"incorrect-synthetic"})
    assert_contract(result,404)
    assert "not found" in result.payload["message"].lower()

def test_api_022_get_own_detail(api_client,own_account):
    result=call(api_client,"GET","/api/getUserDetailByEmail",
                params={"email":own_account["credentials"]["email"]})
    assert_contract(result,200)
    user=result.payload["user"]
    if user.get("email") != own_account["credentials"]["email"] or user.get("name") != own_account["data"]["name"]:
        pytest.fail("Identidad del fixture propio no coincide; valores omitidos",pytrace=False)

def test_api_023_duplicate_account_own_email(api_client,own_account):
    result=call(api_client,"POST","/api/createAccount",data=own_account["data"])
    assert result.code in {400,409}
    assert_contract(result,result.code)

def test_api_024_update_and_readback_owned(api_client,own_account):
    data={**own_account["data"],"name":"QA Fixture Updated","city":"Test City Updated"}
    result=call(api_client,"PUT","/api/updateAccount",data=data)
    assert_contract(result,200)
    detail=call(api_client,"GET","/api/getUserDetailByEmail",
                params={"email":own_account["credentials"]["email"]})
    assert_contract(detail,200)
    updated=detail.payload.get("user",{})
    if updated.get("name") != data["name"] or updated.get("city") != data["city"]:
        pytest.fail("Campos propios actualizados no coinciden; valores omitidos",pytrace=False)

def test_api_025_delete_own_account_and_verify(api_client,own_account):
    own_account["delete_attempted"]=True
    result=call(api_client,"DELETE","/api/deleteAccount",data=own_account["credentials"])
    assert_contract(result,200)
    assert "deleted" in result.payload["message"].lower()
    verify_absent(api_client,own_account["credentials"])
    own_account["deleted"]=True
