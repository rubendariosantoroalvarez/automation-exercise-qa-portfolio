# Portfolio QA — informe consolidado
## Automation Exercise | QA Manual, Automation, API REST y SQL

**Sesión de pruebas:** 23/12/2026, hora local Argentina (UTC−03); parte de los registros corresponde al 24/12 en UTC. Entorno de práctica público Automation Exercise. Pruebas UI y API remotas ejecutadas en Windows aislado; comprobaciones offline en Linux. Desarrollo y documentación asistidos por IA. Revisión privada: no publicación autorizada.

## 1. Resumen ejecutivo

El objetivo fue construir un portfolio de QA reproducible, no certificar toda la aplicación. Hay evidencia de navegación, catálogo, búsqueda, autenticación negativa, carrito y API, con diferencias de representación textual documentadas y recuperación segura de las sesiones propias. Los resultados no se modificaron para fabricar una aprobación total.

| Área | Diseñados | Aprobados | Fallos | Bloqueados | Sin ejecutar |
|---|---:|---:|---:|---:|---:|
| UI Selenium/Pytest | 66 | 57 | 4 | 2 | 3 |
| API REST (contratos originales) | 25 | 25 | 0 | 0 | 0 |
| SQLite local | 27 | 27 | 0 | 0 | 0 |
| Manual, observación guiada | 86 | 43 | 0 | 2 | 41 |

UI: 57/66 aprobados (86,4% de los diseñados). Seis fallos o bloqueos actuales y tres pendientes no son aprobaciones. API: 25/25 contratos originales vigentes con pruebas reales acumuladas en tres versiones; no fue una ejecución monolítica. SQL: 27/27 local, sin acceso a la base del sitio. Manual: la observación guiada no constituye ejecución humana de todos los casos.

**Decisión:** entregable educativo con alcance verificable y limitaciones abiertas. No se confirmó defecto funcional del producto. No se publica, no se compra ni se declara certificación.

## 2. Selenium/Pytest: resultados y evolución

Se diseñaron 66 casos mediante Page Objects con esperas explícitas, aserciones trazables y fixture aislada. El navegador cloud no alcanzó un inicio válido; el runner Windows sí permitió ejecutar el sitio con perfiles propios temporales. La autorización de consentimiento se limitó a estos perfiles, sólo mediante el control nativo conocido. Se conservaron las versiones fallidas de arranque y consentimiento: V1 fallo, V2 skip por CMP, V5 bloqueado antes del sitio y V6 primer PASS real. No se ocultó el aviso ni se alteraron controles.

- Lectura: 40 casos ejecutados; 36 aprobados y cuatro fallos de etiquetas visibles.
- Autenticación negativa: seis casos aprobados V17 tras precisar precondiciones y datos sintéticos; historial V15 bloqueado sin etapa demostrada preservado.
- Carrito invitado: diez aprobados incluyendo UI051 revalidado, UI057 bloqueado y UI058 pendiente.
- Cuenta propia: UI059 PASS (primera etapa de alta sintética, sin Create Account; doble404 API de ausencia, retiro registro y perfil). UI060/061 PASS con dos cuentas sintéticas propias y ciclo de ocho solicitudes cada una: crear201, propiedad exacta, borrar200 y dos404; registros y perfiles retirados. UI062 bloqueado en V40 preflight antes de tercera creación, retiro local preventivo V44 sin contacto remoto; revalidación V43-P PASS tras espera positiva antes del registro y rechazo de contraseña errónea. UI063 PASS independiente, duplicado propio rechazado en /signup. Ambos crearon únicamente una cuenta sintética por caso, verificaron propiedad inmediata/predelete, borraron y dual404, ocho API HTTP200 cada uno, registro/perfil/procesos0. UI064 BLOCKED antes del click checkout; limpieza propia verificada. UI058/065/066 no ejecutados por precondiciones no demostradas. Los casos quedan delimitados, con guardas de propiedad, presupuesto y recuperación privada. Ver evidence/windows-own-registration-v38/. No se contabiliza un caso sólo por haber escrito su fuente.

### Hallazgo UI051: posible falso positivo del oráculo textual

V18 quedó bloqueado por el control nativo de cierre del modal; V20 recuperó exactamente la línea propia y retiró el perfil tras comprobar carrito vacío. V25 observó que el botón omitía el atributo type y se resolvía como submit por defecto, sin formulario asociado. La corrección del guard en V28 permitió el cierre normal: el segundo producto quedó en el carrito, pero falló la comparación nombre/importe.

V31 reprodujo de forma dirigida la discrepancia. Ambos destinos correspondían al mismo ID2. Se capturaron por separado:

| Campo ID2 | Detalle esperado | Carrito observado |
|---|---|---|
| Identidad | /product_details/2 | /product_details/2 |
| Nombre visible | Men  Tshirt (dos espacios) | Men Tshirt (uno) |
| Precio unitario | 400 | 400 |
| Cantidad | 2 | 2 |
| Importe total | 800 | 800 |

El control ID1 Blue Top mostró coincidencia de nombre y valores 500/1/500. El cálculo del importe de ID2 coincidió. En el detalle se encontraron dos enlaces visibles al mismo ID2, con textos Men y Tshirt; en el carrito un enlace al mismo ID con el nombre completo. La estructura de representación difiere, pero la causa del marcado o publicidad no está demostrada. Esto no es evidencia de un defecto de precio, cantidad ni producto equivocado.

El caso oficial 12 exige ambos productos, precios, cantidades e importes; no exige espacios internos idénticos. Con autorización, V36 mantuvo ID1 estrictamente igual y aplicó sólo a ID2 equivalencia de espacios del nombre completo, conservando capitalización y todos los tokens. Se reforzaron ID/precio unitario/cantidad/importe exactos; no se eliminan sufijos ni se cambia el producto esperado. La prueba local ejercitó el criterio. V36 dio un PASS real; en esa ejecución no apareció el indicador de discrepancia raw, por lo que la diferencia anterior no se reprodujo. No se afirma que la normalización se necesitara en esa ejecución o que el sitio se corrigiera.

Evidencia: `evidence/windows-guest-ui051-v28/`, `evidence/windows-guest-ui051-diagnostic-v31/public-comparison.json`, `evidence/windows-guest-ui051-semantic-v36/`. El historial antes/después queda intacto.

### Cuatro fallos visibles que se conservan

UI019 y UI021: nombre en listado distinto del detalle (precio y destino correctos en la muestra observada). UI025 y UI026: etiqueta de un resultado de búsqueda con texto adicional frente al producto esperado y destino correcto. Se observaron ejemplos como "Men  TshirtMen's T-Shirts" y "Stylish DressWomen's Clothing". No se presume si la causa es un enlace publicitario, marcado dinámico, script u otro mecanismo. Los criterios exactos se mantuvieron; una equivalencia de espacios no elimina texto agregado ni justifica aprobar estos casos. Se registran como incidencias de prueba con evidencia y causa pendiente. Ver `docs/issue-observed-ui-labels.md` y matriz UI.

UI034/035: el criterio semántico documentado de categoría admite espacios equivalentes y exige contenido completo/ruta exacta; revalidaciones V11/V11D aprobadas, fallos originales conservados.

### UI057 bloqueado: control de invitación

Tras añadir sólo ID1 qty1, el guard no pudo confirmar asociación nativa del control Proceed To Checkout al modal previsto. No se ejecutó el click, alta, autenticación, orden ni pago. El perfil original se retuvo para recuperación. V35 confirmó la fila exacta, retiró una sola vez y verificó carrito vacío/anónimo, cierre normal y retiro exclusivo del perfil. El diagnóstico mostró una A visible única, sin href ni data-toggle/data-target explícitos, asociada al contenedor conocido; el mecanismo JS no quedó demostrado. El requisito oficial de invitación no prueba el enlace real del control. UI057 sigue BLOCKED; UI058 no ejecutado. No se fuerza el control. Evidencia: `evidence/windows-guest-ui057-held-v32/` y `evidence/windows-guest-ui057-recovery-v35/`.

### UI064 bloqueado limpio y cierre de alcance

V45+V46 comprobó estado anónimo antes de registrar, creó una cuenta sintética propia, verificó identidad y añadió normalmente sólo ID1 qty2. Fila, cantidad e importe del carrito propio verificados. No se pudo confirmar que el control Proceed To Checkout tuviera destino nativo exacto antes de click. No hubo dispatch de checkout, pedido o pago; causa interna de su atributo no capturada, no se presume la estructura de UI057. Se retiró sólo la línea propia, verificó ruta exacta/identidad y carrito vacío, logout anónimo, revalidación propia, delete200 y doble404. Registro, perfil y procesos cero, ACL opt-in restaurada. JUnit un skip 50,638 s, wall52,057 s, sin errores; no se cuenta como PASS. Evidencia: evidence/windows-own-ui064-v46-blocked/.

Pendientes no ejecutados (3): UI058 depende de invitación UI057 no verificada; UI065 depende del mismo control checkout no demostrado en UI064; UI066 carece de valor esperado confirmado del campo form_type de segunda etapa. No forzar ni volver a ejecutar sin evidencia relevante.

## 3. API REST: 25 contratos originales

Se usó Requests y Pytest, solicitudes en serie, límites y circuit breaker ante error de disponibilidad. Se distingue código HTTP de transporte y responseCode del contrato de práctica. Las 18 verificaciones públicas se comprobaron en Windows: V1 16 PASS y dos fallos por exigencia literal no especificada en resultados de búsqueda. V2 separó búsqueda de la hipótesis textual y aprobó 005, 006 y 007. Se preservó el histórico de 005/006. El contrato vigente cuenta 15 V1 sin cambio +3 V2. No se exigió coincidencia literal en el nombre cuando la especificación sólo definía resultados de búsqueda.

Cuenta propia V3: siete casos reales aprobaron (crear, autenticar, contraseña incorrecta, detalle propio, duplicado, actualizar y eliminar). Nueve solicitudes HTTP200 registradas; eliminación responseCode200 y posterior verifyLogin404 confirmados; registro privado retirado. No se confundió este resultado con el criterio futuro adicional de getUserDetailByEmail404 tras borrar. La fuente reforzada exige ambos 404; no se volvió a consultar una cuenta retirada para producir evidencia retrospectiva.

Postman: colección importable de 25 casos, 28 solicitudes en versión futura con limpieza reforzada, scripts verificados sintácticamente (58 comprobaciones JS). No se afirma ejecución del runtime de Postman. El arnés API offline tiene 30 pruebas locales con dobles; las respuestas simuladas no acreditan el endpoint real.

Evidencias principales: `docs/api-execution-matrix.csv`, `docs/api-windows-v1-results.md`, `docs/api-windows-v2-results.md`, `docs/api-windows-v3-own-results.md`; `evidence/windows-api-own-v3/`.

## 4. SQL: 27 pruebas localmente aprobadas

Modelo sintético independiente en SQLite: integridad referencial, claves, restricciones, consultas JOIN, agregación y totales, filtros, agrupaciones, actualizaciones y transacciones/rollback. Cada prueba opera sobre datos de laboratorio, no consulta ni altera datos de Automation Exercise. 27/27 PASS conservados en `docs/sql-execution-2026-12-23.txt`; esquema y queries en `db/`, pruebas en `tests/db/`. La capa SQL no demuestra el almacenamiento interno de la aplicación remota.

## 5. QA manual y trazabilidad

86 casos únicos, 43 observaciones aprobadas, dos bloqueadas, 41 no ejecutadas. Matriz enlaza ID, requisito, pasos, resultados esperado/observado, veredicto y evidencia; revisión guiada, no atribución de ejecución humana ni sustitución por la capa automatizada. Los pendientes incluyen fixtures propias, disponibilidad de herramienta, oráculos insuficientes y restricciones de seguridad. `manual/casos.csv`, `manual/trazabilidad.csv`, `docs/manual-informe.md`, `docs/manual-cross-layer-v8.csv`.

## 6. Arquitectura, CI y control de cambios

Python 3.12, Selenium, Pytest, Page Object Model, Requests, Postman, SQLite, Git, GitHub Actions y formato de incidencia estilo Jira. 650 nodos recolectados en árbol final V46: 66 UI +25 API real +30 arnés API +27 SQL +502 framework. 559 seleccionables offline. Framework final integrado 502/502 PASS (1,32 s), con guardas y scopes actuales; los runs V38 461/461 y V43 75/75 focales son históricos y solapados, no se suman. 27 SQL y 30 API local se respaldan por ejecuciones separadas. No se afirma una única corrida de 559. Se validaron sintaxis/CLI/colección y gate JUnit; CI hospedado no ejecutado. En la edición profesional el workflow es sólo dispatch manual offline, sin trigger push/PR ni jobs live. Ver revisión de seguridad.

Los informes JUnit originales no se reescriben para cambiar resultados. El historial Git posterior a restauración real y los ZIP/deltas con SHA-256 se conservan como respaldo privado; esta edición profesional contiene un snapshot saneado con un nuevo commit real, no el historial anterior. No se falsificaron commits o fechas anteriores. La colección actual no certifica por sí sola el servicio.

## 7. Seguridad, pendientes y decisión

Sin credenciales reales, cuentas ajenas, compras, pagos, contactos, reseñas enviadas, suscripciones ni orden Place Order. Se verifican sólo datos sintéticos propios y se corta el tráfico ante incertidumbre. No se archivaron perfiles, cookies, secretos ni payloads privados. Los efectos de carrito UI051 y UI057 quedaron recuperados. En UI062 no se inició tercera creación; se conservó preventivamente un registro y perfil. V42 bloqueó genéricamente; V43-R localizó fallo en pin SHA-256 de 62 caracteres del script; V44 corrigió exclusivamente los dos hex faltantes, validó todos los pins, retiró el registro inerte mediante ACL nativa y confirmó retiro del perfil original. No navegador/API/sitio en recuperación. El caso sigue bloqueado en su ejecución histórica V40; la corrección V43-P obtuvo PASS posterior sin borrar ese histórico. Confirmación independiente final 24/12/2026 01:18:03.2496933 UTC (23/12 22:18:03 Argentina): inventario canónico 34 copias y 36 directorios temporales, cero registros privados, perfiles retenidos y procesos QA relacionados; ACL opt-in false proceso/usuario/máquina; recurso host libre 11040484–11107856 KiB, WSL 9153092–9153700 KiB y pswpout estable 63422. Sin reconsulta remota ni contenido privado. Evidencia: evidence/windows-final-qa-closure/qa-final-closure.json. El recibo agrupa API y UI al mencionar dual404; la prueba API V3 original sólo confirmó delete200/login404, no detail404; las UI propias posteriores sí ambos 404. La ausencia global se apoya en verificación local y resultados remotos previos, no una prueba adicional.

Acción futura para los cuatro fallos: reproducir únicamente con evidencia nueva que permita identificar la fuente del texto adicional; no borrar sufijos ni adaptar lo esperado sólo para pasar. Para UI057/058, exigir evidencia positiva del control y su destino; si continúa incierto, mantener el bloqueo. El alcance stateful del árbol final se retira, incluso con flag; sólo futuras regresiones de lectura explícitas y autorizadas. Cualquier revalidación stateful requiere nueva autorización y revisión de una versión exacta. No activar orden/pago.

El portfolio es material de práctica y estudio con asistencia IA. El enfoque demuestra trazabilidad, criterio, manejo de bloqueos y comunicación honesta de defectos potenciales, no experiencia laboral inventada. No subir a GitHub ni crear repositorio hasta revisión final y autorización expresa del titular.
