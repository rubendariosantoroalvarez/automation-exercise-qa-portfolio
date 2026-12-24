# API pública — revalidación Windows V2

**23/12/2026 UTC.** Versión exacta del checkpoint V2: SHA-256 8c40d77e718b8aee351bbfcd61b4ed6f2133f3f125111dc25af85dbcdf6130fd.

Se ejecutaron únicamente los tres casos cuyo oráculo cambió después de la revisión. Los tres aprobaron, HTTP 200 y responseCode 200, 3/3 en 4,73 s de Pytest. No hubo escrituras ni nuevas peticiones de los otros casos.

| Caso | Contrato V2 | HTTP / negocio | Duración petición | Coincidencia literal de nombre (exploratoria) |
|---|---|---|---:|---|
| API-005 top | Aprobado | 200 / 200 | 2160 ms | 12 de 14; 2 no coinciden |
| API-006 tshirt | Aprobado | 200 / 200 | 519 ms | 2 de 6; 4 no coinciden |
| API-007 jean | Aprobado | 200 / 200 | 485 ms | 3 de 3; 0 no coinciden |

Los tres cumplen lista no vacía, esquema válido e IDs únicos. Las cifras lexicales demuestran que la semántica real observada no equivale a exigir coincidencia literal en todos los nombres; la documentación no especifica ese criterio y no se conserva el cuerpo de respuesta. **No se confirma causa ni defecto de producto.** La hipótesis V1 fallida sigue registrada (005 y 006), y 007 V1 aprobado no se cuenta una segunda vez.

**Estado actualizado de los 18 casos públicos únicos: 18/18 con evidencia aprobada del contrato vigente, en dos versiones: 15 casos sin cambio aprobados V1 + 3 casos corregidos aprobados V2.** Esto NO equivale a un único run íntegro de los 18 bajo V2, no borra los dos fallos históricos V1 y no certifica el resto de la API. Siete casos de cuenta propia aún no ejecutados.

Evidencia: [consola exacta](../evidence/windows-v2/api-search-console.txt), [JUnit](../evidence/windows-v2/api-search-result.xml), [contexto de ejecución](../evidence/windows-v2/README.md), [matriz consolidada](api-execution-matrix.csv) y [resultado histórico V1](api-windows-v1-results.md).
