# Informe de calidad y decisión de alcance — V8

**Fecha:** 23/12/2026 UTC.
**Sistema bajo prueba:** Automation Exercise, entorno público de práctica.
**Decisión:** candidato de portfolio reproducible, **validación funcional remota incompleta**. No certificar el servicio ni tratar omisiones como aprobaciones.

## Resultados verificados y versiones

| Conjunto | Diseñados | Objetivos ejecutados / intentados | Aprobados | Fallos de prueba / bloqueos / pendientes |
|---|---:|---:|---:|---|
| Manual guiado V1+V2+V3+V4 | 86 | 44 intentados (42 completados) | 42 | 2 bloqueados por interacción/evidencia no concluyente, 42 no ejecutados |
| UI Selenium Windows V1 | 66 | 1 | 0 | 1 fallido en nombres visibles; CMP observado; 65 no ejecutados |
| UI Selenium Windows V2 | 66 (mismos IDs) | 1 intento omitido | 0 | 1 bloqueado/skip por consentimiento sin acción, 65 no ejecutados |
| Diagnóstico Windows V3 (no prueba UI adicional) | — | 1 inspección CMP | — | HOLD sin rechazo inequívoco o todas las preferencias Off comprobadas; sin aceptación, sin confirmación y cierre normal |
| UI Selenium Windows V5 | 66 (mismos IDs) | 1 omitido pre-site | 0 | bloqueado por estado inicial no en blanco; ninguna navegación/consentimiento, normal quit |
| UI Selenium Windows V6 | 66 (mismos IDs) | 1 | 1 | UI-001 aprobó de forma real, perfil temporal QA y consentimiento explícito; 65 no ejecutados |
| UI Selenium Windows V7 | 66 (mismos IDs) | 6 | 6 | UI002/003/004/005/006/008 reales, 0 fallados/omitidos; UI001 previo no repetido; UI007 excluido |
| UI vigente | 66 | 7 únicos | 7 | 59 aún no ejecutados; V1/V2/V5 históricos intactos |
| API pública cloud V1 | 18 | 1 solicitud intentada | 0 | 1 timeout sin respuesta, 17 omitidos por disponibilidad |
| API pública Windows V1 | 18 (mismos IDs) | 18 | 16 | 2 fallidos por hipótesis literal no especificada |
| API búsqueda Windows V2 | 3 (005,006,007) | 3 | 3 | 0 fallados/omitidos; oráculo corregido |
| API pública contrato vigente | 18 únicos | 18 con evidencia vigente | 18 | 15 V1 sin cambio + 3 V2, no un único run íntegro |
| API cuenta propia Windows V3 | 7 | 7 | 7 | 0; nueve solicitudes HTTP200, retiro de registro privado tras borrado y login404 |
| API contrato vigente completo | 25 únicos | 25 con evidencia vigente | 25 | 15 V1 +3 V2 +7 V3, no un único run |
| SQLite laboratorio | 27 | 27 | 27 | 0 |
| Framework local UI/política | 95 | 95 | 95 | 0 (13 V1 + 8 V2 + 20 política ACL V3 + 18 opt-in CMP V5 + 12 normalización V6 + 12 lote V7 + 12 grupos V8) |
| Arnés local API (dobles de prueba) | 30 | 30 | 30 | 0 (23 V1 + 7 V2) |

**Ningún defecto de producto confirmado** en las observaciones realizadas. 152 pruebas locales diferentes aprobadas (27 SQLite + 30 arnés API + 95 framework/política), en ejecuciones separadas. Las 20 pruebas de política Windows se ejecutaron offline en Linux. Una prueba nativa independiente posterior en Windows verificó **6/6 condiciones ACL locales**, sin red ni mutación de cuentas; no añade seis nodos pytest; el CRUD remoto se verificó posteriormente en una ejecución propia e independiente. Recolección V8: 243 nodos, 152 offline seleccionables y 91 live. Las regresiones focales de subconjuntos no se agregan al total. El probe local de excepción CMP terminó en 1 skipped anterior, no se contabiliza como prueba UI ejecutada. V5 añade prueba de política de consentimiento explícito sólo en perfil temporal QA, 18/18 dobles locales (8 y 3 regresiones focales contabilizadas previamente), cinco guardas CLI rechazaron invocaciones no admitidas; V5 ejecutó un intento nativo, omitido antes de sitio por estado inicial no en blanco, sin consentimiento y con cierre normal ([evidencia](../evidence/windows-ui-consent-v5/README.md)). V6 agrega corrección focal de arranque local con 12/12 nuevas pruebas (2 regresiones de frontera ya contabilizadas); prueba nativa V6 aprobó 1/1 UI-001 real con decisión explícita en QA temporal, visibilidad comprobada y cierre normal. V7 añade 12/12 comprobaciones locales de lote read-only exacto de seis casos y 6 rechazos CLI, ejecución real V7 aprobó 6/6 confirmados; una decisión consentida temporal QA, cierre normal y ningún residuo. V8 incorpora 12/12 nuevas pruebas locales de cinco grupos nombrados, colección exacta 8/2/8/7/8 y seis rechazos CLI. Grupos V8 pendientes de ejecución real.

En manual se completó el 48,84 % de casos; se intentó el 51,16 %. API pública Windows V1: 88,89 % aprobado (16/18), dos fallos históricos preservados; el contrato actualizado tiene evidencia de 18/18 únicos (100 % del conjunto público), a través de dos versiones. API cuenta propia 7/7; API completa 25/25 únicos con evidencia vigente entre tres versiones. UI 7/66 aprobados funcionales reales (10,61 %), 59 no ejecutados; bloqueos/fallo históricos intactos. No sumar versiones de los mismos IDs como cobertura adicional.

## Evidencias y trazabilidad

- Manual: [casos consolidados](../manual/casos.csv), [trazabilidad](../manual/trazabilidad.csv), [métricas](../manual/metricas.json), [informe](manual-informe.md). V1 y V2 históricos conservados; V2 [delta](../manual/manual-delta-v2.csv) y [recorrido](../manual/evidencias/observacion-readonly-v2-2026-12-23.md); V3 [delta](../manual/manual-delta-v3.csv) y [recorrido](../manual/evidencias/observacion-readonly-v3-2026-12-23.md); V4 [delta](../manual/manual-delta-v4.csv) y [recorrido](../manual/evidencias/observacion-readonly-v4-2026-12-23.md).
- UI: [preflight cloud](../evidence/ui-preflight.md), [Windows V1](../evidence/windows-v1/README.md), [revalidación V2](ui-windows-v2-results.md), [trazabilidad](ui-traceability.csv). Smoke local Windows pasó; **UI-001 falló V1** (0 nombres visibles con CMP observado), luego **se omitió V2** por el guard de privacidad, sin consentimiento y con quit normal. No se reclasifica el fallo V1 ni la omisión V2 como aprobación funcional. Diagnóstico posterior [Windows CMP V3](../evidence/windows-cmp-v3/README.md): 211 asociados, sin rechazo explícito ni todas las preferencias verificadas Off; se detuvo sin acción de consentimiento. No se contabiliza como nuevo caso UI. V5 [omitido antes de sitio](../evidence/windows-ui-consent-v5/README.md); V6 [UI001 aprobado real](../evidence/windows-ui-consent-v6/README.md), un click autorizado de consentimiento en perfil QA verificado, título, slider y nombres visibles aprobados; cierre normal, no perfiles/procesos residuales. El [lote V7](ui-readonly-batch-v7.md) aprobó 6/6 real: [evidencia](../evidence/windows-ui-navigation-v7/README.md), un click consentido, navegación de lectura y cierre confirmado. [Auditoría de casos restantes](ui-safe-lanes-audit.md).
- API: [ejecución cloud](api-results.md), [Windows V1](api-windows-v1-results.md), [Windows V2](api-windows-v2-results.md), [ciclo propio Windows V3](api-windows-v3-own-results.md), [matriz consolidada](api-execution-matrix.csv), [plan](api-plan.md), [colección](../postman/automation-exercise.postman_collection.json). V2 midió lexicalidad top12/14, tshirt2/6 y jean3/3 por nombre mientras contrato pasó 3/3; la semántica del filtro no equivale a inclusión literal universal, y no se confirma defecto.
- DB: [laboratorio](sql-laboratorio.md), [ejecución](sql-execution-2026-12-23.txt), [fuente y SHA](sql-execution-source-sha256.txt).
- Framework: [V1](review-corrections.md), [15 nuevas aprobadas V2](../evidence/v2-local-run.txt), [política ACL V3 20/20](../evidence/windows-acl-policy-run.txt), [regresión POSIX](../evidence/v3-posix-regression.txt). [Diseño de recuperación Windows](windows-private-acl.md) y [prueba nativa 6/6](../evidence/windows-acl-native-v3/NATIVE_ACL_PROOF.md).
- CI: [.github/workflows/qa.yml](../.github/workflows/qa.yml) especificado y [auditado localmente](ci-validation.md): selección 12 API/8 UI y gate 8/8 fixtures JUnit; aún sin ejecución GitHub ni enlace a run. Postman 27 peticiones/25 casos, sintaxis 56 scripts comprobados, colección no ejecutada.
- [Cambios V4](v4-change-summary.md), [Cambios V3](v3-change-summary.md), [histórico V2](v2-change-summary.md), [informe V2 previo](quality-report-v2.md).

## Problemas observados (no defectos confirmados del producto)

| ID | Hallazgo | Evidencia / estado |
|---|---|---|
| ENV-001 | Chrome cloud no crea socket (EPERM) aun en página local data:. | Windows local compatible; no se desactivaron protecciones. |
| ENV-002 | Primera petición GET productsList cloud: ReadTimeout sin HTTP. | Por separado Windows público recibió 18/18 HTTP200; no atribuir caída general. |
| OBS-001 | Intersticial publicitario en recorridos guiados. | Cerrado mediante control accesible, no consentimiento. No defecto. |
| OBS-002 | UI-001 V1 falló con CMP de privacidad visible. | V2 bloqueado/omitido correctamente sin aceptar ni confirmar; V3 diagnóstico HOLD sin decisión de privacidad; V5 bloqueo local antes de sitio; V6 aprobó UI001 en perfil temporal QA con decisión explícita. Los registros anteriores se conservan. |
| OBS-003 | API005 top/API006 tshirt V1 no cumplen regla literal de nombre. | Regla no especificada por fuente oficial. V2 contract PASS 3/3, lexicalidad registrada separadamente y fallos V1 intactos. |
| OBS-004 | M-043 bloqueado al localizar subcategoría Tops. | Visible previamente, selector expiró; no se confirmó destino ni defecto. |
| OBS-005 | M-032 resultado condicional de carrusel no concluyente. | Se observaron los mismos tres recomendados después de pulsar flecha; no se comprobó otro conjunto disponible. Bloqueado, no defecto confirmado. |
| ENV-003 | Mutaciones Windows requieren prueba owner-only ACL y recuperación local. | Probe inicialmente retenido por memoria; después 6/6 condiciones locales Windows aprobadas en copia QA verificada, sin red. Opt-in desactivado por defecto. Ciclo remoto propio 7/7 posteriormente aprobado, cierre confirmado y registro retirado. |

No hay tickets Jira enviados; se proporciona el formato para registrarlos si se confirma un defecto.

## Criterios de aceptación restantes

1. No repetir las 18 pruebas públicas ya verificadas sin un cambio que lo motive. El ciclo de siete casos propios pasó una vez con recuperación privada verificada y opt-in explícito; no repetir sin cambio relevante.
2. En Selenium no aceptar ni confirmar privacidad/consentimiento ambiguo. V5 agrega opt-in explícito y acotado a UI-001, perfil QA nuevo y control de consentimiento exacto; sin opt-in, sigue bloqueado. V5 quedó bloqueado antes del sitio; V6 corrigió exclusivamente el inicio local conocido y aprobó UI-001 en Windows. V7 verificó seis navegaciones de lectura; no repetir UI001 ni los seis. V8 prepara cinco grupos de lectura exactos; ejecutar sólo un grupo autorizado tras revisión. Nunca ocultar ni simular visibilidad. [Plan de reanudación](ui-resume-plan.md). No activar Place Order ni pagos.
3. Windows: prueba nativa ACL local completada 6/6, mantener permisos de ancestros y otras carpetas intactos. Se verificó el CRUD propio en una ejecución separada, con registro retirado y opt-in deshabilitado en lectura posterior. No habilitar escrituras automáticas.
4. Completar los 42 manuales pendientes y los dos intentos bloqueados cuando sea técnicamente seguro, sin convertir observaciones guiadas en ejecución humana manual. [Plan de alcance pendiente](manual-next-safe-cases.md): 2 lectura condicionados, 35 requieren fixture propia, 5 oráculo insuficiente. No ejecución ni aprobación adicional.
5. Conectar exclusivamente el GitHub autorizado, publicar sólo tras revisión y decisión del alcance verificable, confirmar Actions mediante un enlace real al run. El badge no acredita ejecución previa.
6. Verificar ausencia de credenciales, rutas de sesión, cookies y datos personales antes de publicar evidencia revisada.

El alcance educativo, privacidad y tráfico limitado prevalecen frente al objetivo de ejecutar todas las pruebas de una sola vez. Se conserva el código, evidencia y estado de cada área.
