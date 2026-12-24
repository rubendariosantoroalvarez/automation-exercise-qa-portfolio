# Informe de calidad y decisión de alcance — V3

**Fecha:** 23/12/2026 UTC.  
**Sistema bajo prueba:** Automation Exercise, entorno público de práctica.  
**Decisión:** candidato de portfolio reproducible, **validación funcional remota incompleta**. No certificar el servicio ni tratar omisiones como aprobaciones.

## Resultados verificados y versiones

| Conjunto | Diseñados | Objetivos ejecutados / intentados | Aprobados | Fallos de prueba / bloqueos / pendientes |
|---|---:|---:|---:|---|
| Manual guiado V1+V2 | 86 | 16 intentados (15 completados) | 15 | 1 bloqueado por interacción, 70 no ejecutados |
| UI Selenium Windows V1 | 66 | 1 | 0 | 1 fallido en nombres visibles; CMP observado; 65 no ejecutados |
| UI Selenium Windows V2 | 66 (mismos IDs) | 1 intento omitido | 0 | 1 bloqueado/skip por consentimiento sin acción, 65 no ejecutados |
| API pública cloud V1 | 18 | 1 solicitud intentada | 0 | 1 timeout sin respuesta, 17 omitidos por disponibilidad |
| API pública Windows V1 | 18 (mismos IDs) | 18 | 16 | 2 fallidos por hipótesis literal no especificada |
| API búsqueda Windows V2 | 3 (005,006,007) | 3 | 3 | 0 fallados/omitidos; oráculo corregido |
| API pública contrato vigente | 18 únicos | 18 con evidencia vigente | 18 | 15 V1 sin cambio + 3 V2, no un único run íntegro |
| API cuenta propia | 7 | 0 | 0 | 7 no ejecutados; sin mutaciones |
| SQLite laboratorio | 27 | 27 | 27 | 0 |
| Framework local UI/política | 41 | 41 | 41 | 0 (13 V1 + 8 V2 + 20 política ACL V3) |
| Arnés local API (dobles de prueba) | 30 | 30 | 30 | 0 (23 V1 + 7 V2) |

**Ningún defecto de producto confirmado** en las observaciones realizadas. 98 pruebas locales diferentes aprobadas (27 SQLite + 30 arnés API + 41 framework/política), en ejecuciones separadas. Las 20 pruebas de política Windows se ejecutaron offline en Linux; no prueban una ACL nativa Windows. Recolección V3: 189 nodos, 98 offline seleccionables y 91 live. Las regresiones focales de subconjuntos no se agregan al total. El probe local de excepción CMP terminó en 1 skipped anterior, no se contabiliza como prueba UI ejecutada.

En manual se completó el 17,44 % de casos; se intentó el 18,60 %. API pública Windows V1: 88,89 % aprobado (16/18), dos fallos históricos preservados; el contrato actualizado tiene evidencia de 18/18 únicos (100 % del conjunto público), a través de dos versiones. API cuenta propia 0/7. UI 0/66 aprobados funcionales, sin ocultar el bloqueo. No sumar versiones de los mismos IDs como cobertura adicional.

## Evidencias y trazabilidad

- Manual: [casos consolidados](../manual/casos.csv), [trazabilidad](../manual/trazabilidad.csv), [métricas](../manual/metricas.json), [informe](manual-informe.md). V1 conservado; V2 [delta](../manual/manual-delta-v2.csv) y [recorrido](../manual/evidencias/observacion-readonly-v2-2026-12-23.md).
- UI: [preflight cloud](../evidence/ui-preflight.md), [Windows V1](../evidence/windows-v1/README.md), [revalidación V2](ui-windows-v2-results.md), [trazabilidad](ui-traceability.csv). Smoke local Windows pasó; **UI-001 falló V1** (0 nombres visibles con CMP observado), luego **se omitió V2** por el guard de privacidad, sin consentimiento y con quit normal. No se reclasifica el fallo ni se declara aprobación funcional.
- API: [ejecución cloud](api-results.md), [Windows V1](api-windows-v1-results.md), [Windows V2](api-windows-v2-results.md), [matriz consolidada](api-execution-matrix.csv), [plan](api-plan.md), [colección](../postman/automation-exercise.postman_collection.json). V2 midió lexicalidad top12/14, tshirt2/6 y jean3/3 por nombre mientras contrato pasó 3/3; la semántica del filtro no equivale a inclusión literal universal, y no se confirma defecto.
- DB: [laboratorio](sql-laboratorio.md), [ejecución](sql-execution-2026-12-23.txt), [fuente y SHA](sql-execution-source-sha256.txt).
- Framework: [V1](review-corrections.md), [15 nuevas aprobadas V2](../evidence/v2-local-run.txt), [política ACL V3 20/20](../evidence/windows-acl-policy-run.txt), [regresión POSIX](../evidence/v3-posix-regression.txt). [Diseño de recuperación Windows](windows-private-acl.md) separado de prueba nativa. 
- CI: [.github/workflows/qa.yml](../.github/workflows/qa.yml) especificado; aún sin ejecución GitHub ni enlace a run. Postman 27 peticiones/25 casos, sintaxis 56 scripts comprobados, colección no ejecutada.
- [Cambios V3](v3-change-summary.md), [histórico V2](v2-change-summary.md), [informe V2 previo](quality-report-v2.md).

## Problemas observados (no defectos confirmados del producto)

| ID | Hallazgo | Evidencia / estado |
|---|---|---|
| ENV-001 | Chrome cloud no crea socket (EPERM) aun en página local data:. | Windows local compatible; no se desactivaron protecciones. |
| ENV-002 | Primera petición GET productsList cloud: ReadTimeout sin HTTP. | Por separado Windows público recibió 18/18 HTTP200; no atribuir caída general. |
| OBS-001 | Intersticial publicitario en recorridos guiados. | Cerrado mediante control accesible, no consentimiento. No defecto. |
| OBS-002 | UI-001 V1 falló con CMP de privacidad visible. | V2 bloqueado/omitido correctamente sin aceptar ni confirmar; 0 aprobación funcional. |
| OBS-003 | API005 top/API006 tshirt V1 no cumplen regla literal de nombre. | Regla no especificada por fuente oficial. V2 contract PASS 3/3, lexicalidad registrada separadamente y fallos V1 intactos. |
| OBS-004 | M-043 bloqueado al localizar subcategoría Tops. | Visible previamente, selector expiró; no se confirmó destino ni defecto. |
| ENV-003 | Mutaciones Windows requieren prueba owner-only ACL y recuperación local. | Candidato V3 de Win32 y controles policy offline; copia Windows preparada, cinco hashes exactos, probe nativo no admitido por guard de intercambio en aumento. No habilitar cuentas hasta comprobarlo en copia QA aislada. |

No hay tickets Jira enviados; se proporciona el formato para registrarlos si se confirma un defecto.

## Criterios de aceptación restantes

1. No repetir las 18 pruebas públicas ya verificadas sin un cambio que lo motive. Los siete casos de cuenta propia requieren recuperación privada previamente verificada y autorización/opt-in explícito.
2. En Selenium no aceptar ni confirmar privacidad/consentimiento ambiguo. Si el entorno presenta un rechazo inequívoco autorizado, usarlo por vía normal; de otro modo registrar bloqueo. Sólo realizar un smoke nuevo si cambia de manera verificable esa condición; nunca ocultar ni simular visibilidad. No activar Place Order ni pagos.
3. Windows: verificar prueba nativa local ACL antes de cualquier cuenta sintética, mantener permisos de ancestros y otras carpetas intactos. Las pruebas offline no sustituyen esa evidencia.
4. Completar los 70 manuales pendientes y el intento bloqueado cuando sea técnicamente seguro, sin convertir observaciones guiadas en ejecución humana manual.
5. Conectar exclusivamente el GitHub autorizado, publicar sólo tras revisión y decisión del alcance verificable, confirmar Actions mediante un enlace real al run. El badge no acredita ejecución previa.
6. Verificar ausencia de credenciales, rutas de sesión, cookies y datos personales antes de publicar evidencia revisada.

El alcance educativo, privacidad y tráfico limitado prevalecen frente al objetivo de ejecutar todas las pruebas de una sola vez. Se conserva el código, evidencia y estado de cada área.
