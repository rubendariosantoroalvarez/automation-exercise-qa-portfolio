"""One exact owned API fixture, double readback before retirement; no retries."""
from api.client import assert_contract


def verify_absent(client,credentials,*,login=None):
    if login is None:
        login=client.call("POST","/api/verifyLogin",data=credentials,cleanup=True)
    assert_contract(login,404)
    detail=client.call("GET","/api/getUserDetailByEmail",params={"email":credentials["email"]},cleanup=True)
    assert_contract(detail,404)
    if detail.payload.get("user"):
        raise AssertionError("Own synthetic account detail remains despite absence code")


def cleanup_owned_fixture(client,state):
    """Teardown may act only if no previous delete was attempted and owned identity confirmed."""
    if state.get("deleted"):
        return
    if state.get("delete_attempted") or client.halted:
        raise AssertionError("Prior deletion or availability uncertain; preserve recovery record")
    credentials=state["credentials"]
    login=client.call("POST","/api/verifyLogin",data=credentials,cleanup=True)
    if login.code==404:
        verify_absent(client,credentials,login=login)
        state["deleted"]=True
        return
    assert_contract(login,200)
    detail=client.call("GET","/api/getUserDetailByEmail",params={"email":credentials["email"]},cleanup=True)
    assert_contract(detail,200)
    user=detail.payload.get("user")
    if not isinstance(user,dict) or user.get("email")!=credentials["email"]:
        raise AssertionError("Own synthetic identity mismatch; values withheld")
    state["delete_attempted"]=True
    deleted=client.call("DELETE","/api/deleteAccount",data=credentials,cleanup=True)
    assert_contract(deleted,200)
    verify_absent(client,credentials)
    state["deleted"]=True
