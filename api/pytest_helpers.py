import pytest
from api.client import ApiUnavailable

def request_or_skip(client, method, endpoint, **kwargs):
    if client.halted:
        pytest.skip("Circuito de disponibilidad abierto; no se reintenta")
    if client.sent>=29 and not kwargs.get("cleanup"):
        pytest.skip("Presupuesto API agotado; reserva disponible para limpieza propia")
    try:
        return client.call(method,endpoint,**kwargs)
    except ApiUnavailable as error:
        pytest.fail(str(error),pytrace=False)
