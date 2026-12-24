# Informe de calidad y decisión de alcance — V2

**Fecha de comprobación:** 23/12/2026 UTC.  
**Sistema bajo prueba:** Automation Exercise, entorno público de práctica.  
**Decisión:** candidato de portfolio reproducible, **validación funcional remota incompleta**. No afirmar certificación end-to-end del servicio, aprobación de las pruebas bloqueadas ni ejecución CI hospedada.

## Resultados verificados y versiones

| Conjunto | Diseñados | Objetivos ejecutados / intentados | Aprobados | Fallos de prueba / bloqueos / pendientes |
|---|---:|---:|---:|---|
| Manual guiado V1+V2 | 86 | 16 intentados (15 completados) | 15 | 1 bloqueado por interacción, 70 no ejecutados |
| UI Selenium Windows V1 | 66 | 1 | 0 | 1 fallido en nombres visibles; CMP observado; 65 no ejecutados |
| UI Selenium V2 | 66 (mismos IDs) | 0 | 0 | Revalidación de bloqueo pendiente; no reclasificar fallo V1 |
| API pública cloud V1 | 18 | 1 solicitud intentada | 0 | 1 timeout sin respuesta, 17 omitidos por disponibilidad |
| API pública Windows V1 | 18 (mismos IDs) | 18 | 16 | 2 fallidos por hipótesis literal no especificada |
| API búsqueda V2 | 3 (005,006,007) | 0 | 0 | Oráculo modificado, pendiente de revalidación; otros 15 mantienen evidencia V1 |
| API cuenta propia | 7 | 0 | 0 | 7 no ejecutados; sin mutaciones |
| SQLite laboratorio | 27 | 27 | 27 | 0 |
| Framework local UI | 21 | 21 | 21 | 0 (13 V1 + 8 V2) |
| Arnés local API (dobles de prueba) | 30 | 30 | 30 | 0 (23 V1 + 7 V2) |

**Ningún defecto de producto confirmado** en las observaciones realizadas. 78 pruebas locales diferentes aprobadas (27 SQLite + 30 arnés API + 21 framework), en ejecuciones separadas. Los casos V1 aprobados no se repitieron para sumar resultados. Una regresión focal de origen 3/3 y la prueba de parámetro corregida 1/1 no se agregan al total; son subconjuntos ya contabilizados. El probe local de excepción CMP terminó en 1 skipped, no se contabiliza como prueba UI ejecutada.

La recolección global V2 selecciona 169 nodos (91 live + 78 offline). No sumar las filas V1/V2 de los mismos IDs como cobertura única ni confundir diseño con ejecución. En manual se completó el 17,44 % de casos; se intentó el 18,60 %. En API pública Windows V1 aprobaron el 88,89 % (16/18), con dos discrepancias exploratorias que no acreditan defecto.

## Evidencias y trazabilidad

- Manual: [casos consolidados](../manual/casos.csv), [trazabilidad](../manual/trazabilidad.csv), [métricas](../manual/metricas.json), [informe](manual-informe.md). V1 conservado; V2 [delta](../manual/manual-delta-v2.csv) y [recorrido](../manual/evidencias/observacion-readonly-v2-2026-12-23.md).
- UI: [preflight cloud](../evidence/ui-preflight.md), [Windows V1](../evidence/windows-v1/README.md), [trazabilidad](ui-traceability.csv). Local data smoke Windows pasó; **UI-001 falló** y se conserva la salida original. CMP observado en diagnóstico independiente, sin aceptar datos ni publicidad; 34 tarjetas DOM, 3 visibles, 34 nodos de nombre y 0 nombres visibles (textContent no equivale a visibilidad). No se demostró otra causa raíz. V2 no acepta ni confirma la privacidad y espera texto efectivamente mostrado; [pruebas locales V2](../evidence/v2-local-run.txt).
- API: [ejecución cloud](api-results.md), [ejecución Windows V1](api-windows-v1-results.md), [matriz caso por caso](api-execution-matrix.csv), [plan](api-plan.md), [colección](../postman/automation-exercise.postman_collection.json). La documentación indica una lista de productos buscados, no pertenencia literal de cada producto.name. V1 discrepó en top/tshirt; no se conservó cuerpo de respuesta. V2 conserva conteo lexical exploratorio y prueba contrato, esquema, no vacío e IDs únicos.
- DB: [laboratorio](sql-laboratorio.md), [ejecución](sql-execution-2026-12-23.txt), [fuente y SHA](sql-execution-source-sha256.txt).
- Framework: [V1](review-corrections.md), [15 nuevas aprobadas V2](../evidence/v2-local-run.txt), [corrección advertencia](../evidence/v2-warning-fix.txt), [regresión origen](../evidence/v2-origin-regression.txt), [probe bloqueo CMP](../evidence/v2-consent-hook-probe.txt). Son controles locales; no pruebas contra el sitio.
- CI: [.github/workflows/qa.yml](../.github/workflows/qa.yml) especificado; aún sin ejecución GitHub ni enlace a run. Postman 27 peticiones/25 casos, sintaxis 56 scripts comprobados, no ejecutado.
- [Cambios y preservación de versionado](v2-change-summary.md).

## Problemas observados (no defectos confirmados del producto)

| ID | Hallazgo | Evidencia / estado |
|---|---|---|
| ENV-001 | Chrome cloud no crea socket (EPERM) aun en página local data:. | Windows local compatible; no se desactivaron protecciones. |
| ENV-002 | Primera petición GET productsList cloud: ReadTimeout sin HTTP. | Por separado Windows público recibió 18/18 HTTP200; no atribuir caída general. |
| OBS-001 | Intersticial publicitario en recorridos guiados. | Cerrado mediante control accesible, no consentimiento. No defecto. |
| OBS-002 | UI-001 V1 falló con 0 nombres renderizados y CMP de privacidad visible. | Gestión mostró Aceptar todo y Confirmar opciones, sin rechazo inequívoco; no se confirmó ni aceptó. V2 clasifica bloqueo/omitido, sin borrar fallo V1. |
| OBS-003 | API005 top/API006 tshirt V1 no cumplen regla literal de nombre. | Regla no especificada por fuente oficial, no se confirmó causa; V2 observa lexicalidad aparte y debe ser revalidada. |
| OBS-004 | M-043 bloqueado al localizar subcategoría Tops. | Visible en observación previa, selector de interacción expiró; no se confirmó destino ni defecto. |

No hay tickets Jira enviados; se proporciona el formato para registrarlos si se confirma un defecto.

## Criterios de aceptación restantes

1. Validar V2 de búsqueda con sólo los tres casos cuyo oráculo cambió, en red autorizada y saludable. No repetir los otros resultados V1 sin motivo.
2. En Selenium, no aceptar ni confirmar privacidad/consentimiento ambiguo. Si el entorno presenta un rechazo inequívoco autorizado, usarlo por vía normal; de otro modo registrar bloqueo. Sólo ejecutar un caso UI V2 por intento de smoke antes de ampliar; nunca ocultar ni simular visibilidad.
3. Cuenta propia: lectura saludable primero, recuperación privada confirmada; Windows escrituras bloqueadas hasta ACL específicas verificadas. No compras ni activar Place Order.
4. Completar los 70 manuales pendientes y el intento bloqueado cuando sea técnicamente seguro, sin convertir observaciones guiadas en ejecución humana manual.
5. Conectar exclusivamente el GitHub autorizado, publicar sólo tras revisión y decisión del alcance verificable, confirmar Actions mediante un enlace real al run. No presentar el badge como evidencia previa.
6. Verificar ausencia de credenciales, rutas de sesión, cookies y datos personales antes de publicar evidencia revisada.

El alcance educativo, privacidad y tráfico limitado prevalecen frente al objetivo de ejecutar todas las pruebas de una sola vez. Se conserva el código, evidencia y estado de cada área.
