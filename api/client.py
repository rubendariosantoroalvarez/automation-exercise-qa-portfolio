"""Separación HTTP/JSON, ritmo, límite y evidencia sin datos sensibles."""
from dataclasses import dataclass, field
import json
import time
import requests
from support.settings import BASE_URL

ALLOWED_BASE_URL = "https://automationexercise.com"
ENDPOINTS = frozenset({
    "/api/productsList", "/api/brandsList", "/api/searchProduct",
    "/api/verifyLogin", "/api/createAccount", "/api/updateAccount",
    "/api/deleteAccount", "/api/getUserDetailByEmail",
})

class ApiUnavailable(RuntimeError):
    """No enviar más solicitudes si hay problemas de disponibilidad."""

@dataclass(frozen=True)
class ApiResult:
    http_status: int
    payload: dict = field(repr=False)
    elapsed_ms: int

    @property
    def code(self) -> int:
        return int(self.payload["responseCode"])

class ApiClient:
    def __init__(self, base_url: str = BASE_URL):
        if base_url.rstrip("/") != ALLOWED_BASE_URL:
            raise ValueError("Sólo se permite el sitio de práctica autorizado")
        self.base_url = ALLOWED_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({"Accept":"application/json"})
        self.sent = 0
        self.last = None
        self.halted = False

    def close(self):
        self.session.close()

    def call(self, method: str, endpoint: str, *, data=None, params=None,
             cleanup: bool = False) -> ApiResult:
        if endpoint not in ENDPOINTS:
            raise ValueError("Endpoint fuera del alcance documentado")
        if method.upper() not in {"GET","POST","PUT","DELETE"}:
            raise ValueError("Método fuera del alcance documentado")
        if self.halted:
            raise ApiUnavailable("Circuito de disponibilidad abierto")
        if self.sent >= (30 if cleanup else 29):
            raise ApiUnavailable("Presupuesto de solicitudes agotado")
        now = time.monotonic()
        if self.last is not None:
            time.sleep(max(0, 2 - (now-self.last)))
        self.last = time.monotonic()
        self.sent += 1
        start = time.monotonic()
        try:
            response = self.session.request(
                method.upper(), self.base_url+endpoint, data=data, params=params,
                timeout=(8, 15), allow_redirects=False,
            )
        except requests.RequestException as exc:
            self.halted = True
            raise ApiUnavailable(f"Transporte indisponible: {type(exc).__name__}") from None
        elapsed = round((time.monotonic()-start)*1000)
        if response.status_code in {401,403,429} or response.status_code >= 500:
            self.halted = True
            print(json.dumps({"method":method,"endpoint":endpoint,"http":response.status_code,
                              "elapsed_ms":elapsed,"sequence":self.sent,"halted":True}))
            raise ApiUnavailable(f"Disponibilidad HTTP {response.status_code}")
        try:
            payload = response.json()
        except ValueError:
            self.halted = True
            print(json.dumps({"method":method,"endpoint":endpoint,"http":response.status_code,
                              "elapsed_ms":elapsed,"sequence":self.sent,"json":False}))
            raise AssertionError("El cuerpo no es JSON válido") from None
        raw_code = payload.get("responseCode") if isinstance(payload, dict) else None
        if type(raw_code) is int and 100 <= raw_code <= 599:
            code = raw_code
        elif type(raw_code) is str and len(raw_code) == 3 and raw_code.isascii() and raw_code.isdecimal() and 100 <= int(raw_code) <= 599:
            code = int(raw_code)
        else:
            self.halted = True
            print(json.dumps({"method":method,"endpoint":endpoint,"http":response.status_code,
                              "elapsed_ms":elapsed,"sequence":self.sent,"contract":False}))
            raise AssertionError("Falta contrato JSON responseCode numérico")
        if code in {401,403,429} or code>=500:
            self.halted=True
            print(json.dumps({"method":method,"endpoint":endpoint,"http":response.status_code,
                              "responseCode":code,"elapsed_ms":elapsed,"sequence":self.sent,"halted":True}))
            raise ApiUnavailable(f"Disponibilidad de negocio {code}")
        # Nunca registrar datos enviados, email, password, tokens o cuerpos completos.
        print(json.dumps({"method":method,"endpoint":endpoint,"http":response.status_code,
                          "responseCode":code,"elapsed_ms":elapsed,
                          "sequence":self.sent}))
        return ApiResult(response.status_code,payload,elapsed)

def assert_contract(result: ApiResult, expected: int):
    """Separar HTTP del código de negocio; aceptar envoltorio HTTP 200."""
    assert result.http_status in {200,expected}, f"HTTP inesperado: {result.http_status}"
    assert result.code == expected, f"responseCode esperado {expected}, recibido {result.code}"

def assert_products(result: ApiResult):
    products=result.payload.get("products")
    assert isinstance(products,list)
    for product in products:
        assert isinstance(product,dict)
        assert isinstance(product["id"],int) and product["id"]>0
        assert isinstance(product["name"],str) and product["name"].strip()
        assert isinstance(product["price"],str) and product["price"].strip()
        assert isinstance(product["brand"],str) and product["brand"].strip()
        assert isinstance(product["category"],dict)
    return products
