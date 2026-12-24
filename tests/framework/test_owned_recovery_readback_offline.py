"""Private account recovery contract doubles only; no record data or network."""
from types import SimpleNamespace
import pytest
from api.client import ApiResult
from scripts.recover_owned_account import recover_one

pytestmark=pytest.mark.offline

class Client:
    def __init__(self,results):self.results=iter(results);self.calls=[]
    def call(self,method,endpoint,**kwargs):
        self.calls.append((method,endpoint));code,payload,http=next(self.results)
        return ApiResult(http,{"responseCode":code,**payload},0)

CREDS={"email":"fixture@example.invalid","password":"synthetic-double-only"}
def data(code,payload=None,http=200):return code,payload or {},http

def test_login404_detail404_can_retire():
    c=Client([data(404),data(404)]);done=[]
    recover_one(c,CREDS,lambda:done.append(True))
    assert len(c.calls)==2 and done and all(m!="DELETE" for m,e in c.calls)

@pytest.mark.parametrize("detail",[
    data(200,{"user":{"email":CREDS["email"]}}),data(404,{"user":{"email":CREDS["email"]}}),data(404,http=500)])
def test_login404_but_detail_inconsistent_holds(detail):
    c=Client([data(404),detail]);done=[]
    with pytest.raises(AssertionError):recover_one(c,CREDS,lambda:done.append(True))
    assert len(c.calls)==2 and not done

def test_exact_owned_delete_then_both_absent_within_five_requests():
    c=Client([data(200,{"message":"exists"}),data(200,{"user":{"email":CREDS["email"]}}),data(200),data(404),data(404)])
    done=[]
    recover_one(c,CREDS,lambda:done.append(True))
    assert len(c.calls)==5 and sum(m=="DELETE" for m,e in c.calls)==1 and done

def test_wrong_owner_never_delete():
    c=Client([data(200,{"message":"exists"}),data(200,{"user":{"email":"different@example.invalid"}})])
    done=[]
    with pytest.raises(AssertionError):recover_one(c,CREDS,lambda:done.append(True))
    assert len(c.calls)==2 and not done and all(m!="DELETE" for m,e in c.calls)

def test_delete_detail_still_present_preserves_record_without_retry():
    c=Client([data(200,{"message":"exists"}),data(200,{"user":{"email":CREDS["email"]}}),data(200),data(404),data(200)])
    done=[]
    with pytest.raises(AssertionError):recover_one(c,CREDS,lambda:done.append(True))
    assert len(c.calls)==5 and sum(m=="DELETE" for m,e in c.calls)==1 and not done
