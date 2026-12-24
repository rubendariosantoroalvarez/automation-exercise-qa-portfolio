# Plan y cobertura API

Fuente de alcance: [API Testing oficial](https://automationexercise.com/api_list) (consulta 23/12/2026). Plataforma de práctica pública; no representa un entorno productivo propio. La colección reproduce los 14 escenarios oficiales y agrega límites derivados y validaciones de integridad, no pruebas de carga ni técnicas invasivas.

## Política de ejecución

- Sólo HTTPS del dominio explícito; lista permitida de rutas. No seguir redirecciones.
- Un cliente serial; intervalo mínimo de 2 segundos entre inicios de solicitudes, timeout de conexión/lectura 8/15 s; máximo 29 peticiones normales y 1 reserva para limpieza. Sin reintentos de transporte. Ante 429/5xx o error de transporte se detiene el tráfico.
- El conjunto público no crea cuentas. Usa direcciones únicas sintéticas de dominio reservado example.invalid.
- El conjunto de cuenta propia requiere opciones --live y --allow-write. Genera una cuenta única y opera exclusivamente sobre ella; limpia al terminar si el servicio está accesible, incluso ante aserciones fallidas. Si disponibilidad impide limpieza, es un bloqueo explícito, no repetir tráfico.
- No se imprimen cuerpos JSON completos, credenciales, correos ni PII; sólo método, ruta, HTTP, responseCode, duración y secuencia.
- Los códigos HTTP y responseCode JSON se observan por separado. El sitio puede responder HTTP 200 para errores de negocio; se verifica responseCode exacto documentado sin presentarlo como código HTTP. No se exige igualdad de ambos si se usa el envoltorio 200.

## Matriz de casos

| ID | Escenario | API oficial | Expectativa / oráculo |
|---|---|---:|---|
| API-001 | Catálogo de productos no vacío, IDs únicos y campos | 1 | JSON 200, productos válidos |
| API-002 | POST no soportado al catálogo | 2 | JSON 405, mensaje de método |
| API-003 | Catálogo de marcas, IDs únicos y campos | 3 | JSON 200, marcas válidas |
| API-004 | PUT no soportado a marcas | 4 | JSON 405, mensaje de método |
| API-005 | Buscar top | 5 | V2: JSON 200, lista no vacía, esquema válido, IDs únicos; coincidencia literal en nombre como observación exploratoria |
| API-006 | Buscar tshirt | 5 | V2: JSON 200, lista no vacía, esquema válido, IDs únicos; coincidencia literal en nombre como observación exploratoria |
| API-007 | Buscar jean | 5 | V2: JSON 200, lista no vacía, esquema válido, IDs únicos; coincidencia literal en nombre como observación exploratoria |
| API-008 | Buscar sin parámetro | 6 | JSON 400, menciona search_product |
| API-009 | Buscar producto sintético inexistente | Derivado de 5 | JSON 200, lista vacía |
| API-010 | Buscar cadena vacía | Exploratorio 5/6 | 200 con lista válida o 400 con error; no definido oficialmente |
| API-011 | Login sin email | 8 | JSON 400, mensaje de parámetro |
| API-012 | Login sin contraseña | Derivado de 8 | JSON 400, mensaje de parámetro |
| API-013 | Login sin ambos campos | Derivado de 8 | JSON 400, mensaje de parámetro |
| API-014 | Login usuario sintético nunca creado | 10 | JSON 404, mensaje de inexistencia |
| API-015 | DELETE no soportado para login | 9 | JSON 405, mensaje de método |
| API-016 | Login email vacío | Exploratorio 8/10 | 400/404, no reconocimiento de cuenta |
| API-017 | Login contraseña vacía | Exploratorio 8/10 | 400/404, no reconocimiento de cuenta |
| API-018 | Consultar detalle de email único inexistente | Exploratorio 14 | 400/404, sin datos de usuario |
| API-019 | Alta fixture de cuenta propia | 11 | JSON 201, cuenta creada |
| API-020 | Verificar login válido de cuenta propia | 7 | JSON 200, usuario reconocido |
| API-021 | Verificar contraseña incorrecta de cuenta propia | 10 | JSON 404 |
| API-022 | Leer detalle de cuenta propia | 14 | JSON 200, coincide identidad |
| API-023 | Repetir alta de cuenta propia | Derivado de 11 | 400/409; no duplicar cuenta |
| API-024 | Modificar y releer la cuenta propia | 13/14 | JSON 200, campos actualizados |
| API-025 | Borrar el fixture propio y verificar login | 12/10 | JSON 200, login posterior 404 |

Los casos exploratorios tienen oráculos deliberadamente por equivalencia, no códigos específicos inventados. Para API-005..007, la documentación no afirma que todos los nombres incluyan literalmente el término. V1 conservó dos fallos de esa hipótesis en Windows; V2 separa contrato y observación sin alterar la evidencia previa. La revalidación real de los tres casos cambió a 3/3 aprobados de contrato V2. Ver [resultados Windows V1](api-windows-v1-results.md) y [V2](api-windows-v2-results.md). Un fallo observado se conserva y se clasifica por diferencia frente al contrato o por hipótesis derivada.

## Reproducción

Desde raíz con dependencias instaladas:

    python -m pytest --collect-only -q tests/api
    python -m pytest --live --max-live-cases=18 -q -s tests/api/test_public_contract.py
    python -m pytest --live --allow-write --max-live-cases=7 -q -s tests/api/test_owned_account.py

No ejecutar ambos flujos a la vez ni mientras se prueba la UI real. La colección importable está en postman/; 25 escenarios representados inicialmente mediante 27 solicitudes; el código futuro integra 28 (API-024 2 pasos, API-025 3 pasos con doble ausencia). Esta ampliación no se ejecutó en Postman. No se debe ejecutar toda la colección indiscriminadamente.
