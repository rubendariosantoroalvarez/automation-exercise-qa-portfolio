"""Double endpoint absence, exact synthetic identity, never repeat deletion."""
import pytest
from api.client import ApiResult
from support.owned_api_cleanup import verify_absent,cleanup_owned_fixture
pytestmark=pytest.mark.offline

CREDS={"email":"double@example.invalid","password":"double"}
class Client:
    halted=False
    def __init__(self,results):self.results=iter(results);self.calls=[]
    def call(self,method,endpoint,**kwargs):
        self.calls.append((method,endpoint));code,payload,http=next(self.results)
        return ApiResult(http,{"responseCode":code,**payload},0)

def result(code,payload=None,http=200):return code,payload or {},http

@pytest.mark.parametrize("detail",[result(200),result(404,{"user":{"email":CREDS["email"]}}),result(404,http=500)])
def test_detail_absence_required_after_login404(detail):
    c=Client([result(404),detail])
    with pytest.raises(AssertionError):verify_absent(c,CREDS)
    assert len(c.calls)==2

def test_double_absent_retires_without_delete():
    c=Client([result(404),result(404)]);state={"credentials":CREDS}
    cleanup_owned_fixture(c,state)
    assert state["deleted"] and len(c.calls)==2 and all(m!="DELETE" for m,e in c.calls)

def test_owned_teardown_deletes_once_after_identity_and_double_absent():
    c=Client([result(200),result(200,{"user":{"email":CREDS["email"]}}),result(200),result(404),result(404)])
    state={"credentials":CREDS}
    cleanup_owned_fixture(c,state)
    assert state["deleted"] and state["delete_attempted"] and sum(m=="DELETE" for m,e in c.calls)==1

def test_mismatched_identity_no_delete():
    c=Client([result(200),result(200,{"user":{"email":"different@example.invalid"}})])
    state={"credentials":CREDS}
    with pytest.raises(AssertionError):cleanup_owned_fixture(c,state)
    assert not state.get("deleted") and all(m!="DELETE" for m,e in c.calls)

def test_existing_attempt_no_second_action():
    c=Client([]);state={"credentials":CREDS,"delete_attempted":True}
    with pytest.raises(AssertionError):cleanup_owned_fixture(c,state)
    assert not c.calls

def test_delete_readback_incomplete_retains_and_no_retry():
    c=Client([result(200),result(200,{"user":{"email":CREDS["email"]}}),result(200),result(404),result(200)])
    state={"credentials":CREDS}
    with pytest.raises(AssertionError):cleanup_owned_fixture(c,state)
    with pytest.raises(AssertionError):cleanup_owned_fixture(c,state)
    assert len(c.calls)==5 and state["delete_attempted"] and not state.get("deleted")
