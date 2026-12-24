# Ejemplos reales de código / Real code examples

Extractos del código incluido, no pseudocódigo ni código para ejecutar fuera de los límites del portfolio. Los enlaces son rutas relativas. No se incluyen credenciales ni datos de sesión.

## Selenium + Pytest — Page Object y aserción

[tests/ui/test_navigation.py, líneas 24–26](../tests/ui/test_navigation.py#L24-L26)

```python
def test_navigation_from_home(driver, path, selector, expected):
    page = Home(driver).open().nav(path).wait_path(path)
    assert expected.casefold() in page.text(selector).casefold()
```

ES: un test parametrizado separa la navegación y espera del objeto de página de la condición esperada. Este nodo está marcado live: mostrar el ejemplo no autoriza ejecutarlo.

EN: a parameterized test separates the Page Object navigation/wait from the expected condition. This node is marked live; the example is not permission to run it.

## Python — espera con guard de consentimiento

[pages/base.py, líneas 58–66](../pages/base.py#L58-L66)

```python
    def require_clear_consent(self):
        self.assert_origin()
        require_clear_consent(self.driver)

    def guarded(self, condition):
        def ready(driver):
            self.require_clear_consent()
            return condition(driver)
        return ready
```

ES: la condición de espera se ejecuta después de comprobar origen y consentimiento; no se oculta la página ni se simula el éxito.
EN: the wait condition runs after origin and consent checks; the page is not hidden and success is not simulated.

## API REST — contrato HTTP y negocio

[api/client.py, líneas 100–103](../api/client.py#L100-L103)

```python
def assert_contract(result: ApiResult, expected: int):
    """Separar HTTP del código de negocio; aceptar envoltorio HTTP 200."""
    assert result.http_status in {200,expected}, f"HTTP inesperado: {result.http_status}"
    assert result.code == expected, f"responseCode esperado {expected}, recibido {result.code}"
```

ES: distingue HTTP y responseCode del servicio documentado; no presume que todo HTTP200 signifique éxito funcional.
EN: distinguishes HTTP from the application's documented responseCode; HTTP200 alone does not establish a functional pass.

## SQL local — agregación y JOIN

[db/queries.sql, líneas 7–11](../db/queries.sql#L7-L11)

```sql
-- GROUP BY: ventas completadas por categoría.
SELECT p.category,SUM(l.quantity*l.unit_price_cents) AS revenue_cents
FROM customer_order o JOIN order_line l ON l.order_id=o.id
JOIN product p ON p.id=l.product_id WHERE o.status='completed'
GROUP BY p.category ORDER BY p.category;
```

ES: agrupación por categoría de pedidos de una base sintética SQLite; no se consultó la base real del sitio.
EN: category aggregation using synthetic SQLite orders; the actual website database was not queried.
