"""Pruebas offline del arnés HTTP; nunca contactan el sitio."""
import json
import pytest
import requests
import api.client as module
from api.client import ApiClient, ApiUnavailable, ApiResult, assert_contract

pytestmark=[pytest.mark.api,pytest.mark.offline]

class StubResponse:
    def __init__(self,status=200,payload=None):
        self.status_code=status
        self.payload=payload if payload is not None else {"responseCode":200}
    def json(self):
        if isinstance(self.payload,Exception):
            raise self.payload
        return self.payload

@pytest.fixture
def stub(monkeypatch):
    client=ApiClient()
    calls=[]
    responses=[]
    def fake(*args,**kwargs):
        calls.append((args,kwargs))
        result=responses.pop(0)
        if isinstance(result,Exception):
            raise result
        return result
    monkeypatch.setattr(client.session,"request",fake)
    monkeypatch.setattr(module.time,"sleep",lambda s: None)
    try:
        yield client,calls,responses
    finally:
        client.close()

def test_disallowed_base():
    with pytest.raises(ValueError):
        ApiClient("https://example.invalid")

def test_disallowed_path_never_sends(stub):
    c,calls,_=stub
    with pytest.raises(ValueError):
        c.call("GET","/admin")
    assert not calls and c.sent==0

def test_disallowed_method_never_sends(stub):
    c,calls,_=stub
    with pytest.raises(ValueError):
        c.call("PATCH","/api/productsList")
    assert not calls and c.sent==0

def test_no_redirect_follow_and_timeouts(stub):
    c,calls,rs=stub
    rs.append(StubResponse())
    result=c.call("GET","/api/productsList")
    assert_contract(result,200)
    _,kw=calls[0]
    assert kw["allow_redirects"] is False and kw["timeout"]==(8,15)

def test_http_business_code_preserved_separately():
    result=ApiResult(200,{"responseCode":405},2)
    assert_contract(result,405)
    assert result.http_status==200 and result.code==405

def test_wrong_business_code_rejected():
    with pytest.raises(AssertionError):
        assert_contract(ApiResult(200,{"responseCode":400},1),405)

@pytest.mark.parametrize("status",[429,500,503])
def test_circuit_stops_after_unavailable(stub,status):
    c,calls,rs=stub
    rs.append(StubResponse(status))
    with pytest.raises(ApiUnavailable):
        c.call("GET","/api/productsList")
    with pytest.raises(ApiUnavailable):
        c.call("GET","/api/brandsList")
    assert c.halted and c.sent==1 and len(calls)==1

def test_read_timeout_opens_circuit(stub):
    c,calls,rs=stub
    rs.append(requests.exceptions.ReadTimeout("simulated"))
    with pytest.raises(ApiUnavailable,match="ReadTimeout"):
        c.call("GET","/api/productsList")
    with pytest.raises(ApiUnavailable):
        c.call("GET","/api/brandsList")
    assert c.halted and len(calls)==1

def test_request_budget_reserves_cleanup(stub):
    c,calls,rs=stub
    c.sent=29
    with pytest.raises(ApiUnavailable):
        c.call("GET","/api/productsList")
    rs.append(StubResponse())
    c.call("DELETE","/api/deleteAccount",cleanup=True)
    with pytest.raises(ApiUnavailable):
        c.call("DELETE","/api/deleteAccount",cleanup=True)
    assert c.sent==30 and len(calls)==1

def test_record_of_request_excludes_credentials(stub,capsys):
    c,calls,rs=stub
    rs.append(StubResponse(payload={"responseCode":200,"user":{"password":"secret-value"}}))
    c.call("POST","/api/verifyLogin",data={"email":"fixture@example.invalid","password":"secret-value"})
    output=capsys.readouterr().out
    data=json.loads(output)
    assert data["endpoint"]=="/api/verifyLogin" and data["http"]==200
    assert "secret-value" not in output and "fixture@example.invalid" not in output

def test_invalid_json_rejected(stub):
    c,calls,rs=stub
    rs.append(StubResponse(payload=ValueError()))
    with pytest.raises(AssertionError,match="JSON"):
        c.call("GET","/api/productsList")


def test_api_result_repr_redacts_payload():
    result=ApiResult(200,{"responseCode":200,"password":"private-synthetic"},1)
    assert "private-synthetic" not in repr(result)

@pytest.mark.parametrize("status",[401,403])
def test_auth_access_block_opens_circuit(stub,status):
    c,calls,rs=stub
    rs.append(StubResponse(status))
    with pytest.raises(ApiUnavailable):
        c.call("GET","/api/productsList")
    assert c.halted and len(calls)==1

def test_html_or_invalid_json_opens_circuit(stub):
    c,calls,rs=stub
    rs.append(StubResponse(payload=ValueError()))
    with pytest.raises(AssertionError):
        c.call("GET","/api/productsList")
    with pytest.raises(ApiUnavailable):
        c.call("GET","/api/brandsList")
    assert c.halted and len(calls)==1

@pytest.mark.parametrize("payload", [
    pytest.param({"user":{"password":"private-synthetic"}}, id="missing-code"),
    pytest.param({"responseCode":"private-synthetic"}, id="malformed-code"),
    pytest.param({"responseCode":True}, id="bool-code"),
])
def test_review_bad_responsecode_halts_and_redacts(stub,capsys,payload):
    client,calls,responses=stub
    responses.append(StubResponse(payload=payload))
    with pytest.raises(AssertionError,match="responseCode"):
        client.call("GET","/api/productsList")
    with pytest.raises(ApiUnavailable):
        client.call("GET","/api/brandsList")
    assert client.halted and len(calls)==1
    assert "private-synthetic" not in capsys.readouterr().out

@pytest.mark.parametrize("code",[403,429,503])
def test_review_wrapped_business_availability_stops(stub,code):
    client,calls,responses=stub
    responses.append(StubResponse(status=200,payload={"responseCode":code}))
    with pytest.raises(ApiUnavailable,match="negocio"):
        client.call("GET","/api/productsList")
    with pytest.raises(ApiUnavailable):
        client.call("GET","/api/brandsList")
    assert client.halted and len(calls)==1
