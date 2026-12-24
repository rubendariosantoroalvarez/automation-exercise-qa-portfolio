import uuid
import pytest
from api.client import ApiClient, ApiUnavailable, assert_contract
from api.pytest_helpers import request_or_skip
from support.recovery import RecoveryRecord, RecoveryUnavailable
from support.stateful_global import require_global_stateful_clearance, GlobalStatefulHold
from pathlib import Path
from support.owned_api_cleanup import cleanup_owned_fixture

@pytest.fixture(scope="session")
def api_client():
    client=ApiClient()
    try:
        yield client
    finally:
        client.close()

@pytest.fixture
def nonexistent_email():
    return "qa-never-created-"+uuid.uuid4().hex+"@example.invalid"

class OwnedFixture(dict):
    def __repr__(self):
        return "<SyntheticOwnedAccount redacted>"
    __str__ = __repr__


@pytest.fixture(scope="module")
def own_account(api_client, pytestconfig):
    """Una cuenta sintética de esta ejecución; jamás cuentas existentes."""
    if not pytestconfig.getoption("--allow-write",default=False):
        pytest.skip("La cuenta sintética requiere --allow-write")
    try:
        require_global_stateful_clearance()
        Path("reports").mkdir(exist_ok=True)
    except (GlobalStatefulHold,OSError):
        pytest.skip("Global owned QA prior state not clear; synthetic mutation withheld")
    token=uuid.uuid4().hex
    data={
        "name":"QA Fixture","email":f"qa-fixture-{token}@example.invalid",
        "password":"QAf-"+uuid.uuid4().hex+"!",
        "title":"Mr","birth_date":"10","birth_month":"January","birth_year":"1995",
        "firstname":"QA","lastname":"Fixture","company":"Synthetic",
        "address1":"Practice Street 1","address2":"","country":"Canada",
        "zipcode":"A1A1A1","state":"Test State","city":"Test City","mobile_number":"0000000000",
    }
    credentials={"email":data["email"],"password":data["password"]}
    try:
        record=RecoveryRecord.prepare(**credentials)
    except (RecoveryUnavailable,OSError):
        pytest.skip("Private recovery unavailable; synthetic mutation withheld")
    state=OwnedFixture(data=data,credentials=credentials,deleted=False,delete_attempted=False)
    attempted=False
    confirmed=False
    try:
        if api_client.halted:
            record.confirm_cleaned()
            pytest.skip("API no disponible; no se crea cuenta")
        attempted=True
        result=request_or_skip(api_client,"POST","/api/createAccount",data=data)
        assert_contract(result,201)
        confirmed=True
        state["create"]=result
        yield state
    finally:
        if attempted and not state["deleted"]:
            try:
                cleanup_owned_fixture(api_client,state)
            except (ApiUnavailable,AssertionError):
                pytest.fail("Limpieza propia pendiente: identidad, retiro o disponibilidad no confirmados; no reintentar",pytrace=False)

        if attempted and state["deleted"]:
            record.confirm_cleaned()
