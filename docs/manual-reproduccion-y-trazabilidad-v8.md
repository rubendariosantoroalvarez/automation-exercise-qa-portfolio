# QA manual: reproducción segura y triangulación V8

**Corte provisional de evidencias 2026-12-23 UTC (UI V8 surface_catalog; API Windows V3; manual V4).** Este complemento no sustituye los procedimientos existentes, no ejecuta pruebas, no cambia estados ni implica una aprobación futura. El sitio es una práctica pública, no un comercio a utilizar. Todas las cifras corresponden a su canal de prueba; nunca se suman como si fueran casos funcionales independientes.

## Lectura del mapa por capas

El [mapa de correspondencias de 86 IDs](manual-cross-layer-v8.csv) cruza el catálogo manual actual con temas de Selenium y API. Cada fila conserva literalmente estado manual y referencia a evidencia manual; las columnas siguientes identifican objetivos próximos, no equivalencias. Una correspondencia puede compartir sólo el objeto, ruta o requisito (por ejemplo, producto, búsqueda, login); un caso API no demuestra el formulario, el foco, el navegador o el orden de interacción, y un caso Selenium no convierte una prueba manual pendiente en aprobada. Los campos vacíos significan ausencia de cobertura temática próxima identificada. Las referencias concretas de implementación y evidencia se encuentran en [matriz UI](ui-traceability.csv), [matriz API](api-execution-matrix.csv) y [manual](../manual/casos.csv).

| Capa | Corte verificado | Qué afirma |
|---|---|---|
| Manual guiado V4 | 42/86 aprobados, 2 bloqueados, 42 pendientes; 0 fallidos, 0 defectos confirmados del producto | Observación de objetivos de prueba en navegador cloud, no ejecución humana independiente. |
| Selenium V8 | 12/66 aprobaciones reales únicas (V6:1, V7:6, V8:5), 1 fallo UI-019 de lote V8 conservado, 2 seleccionados no ejecutados UI-020/021 por fail-fast. | Evidencia Windows Selenium separada. Quedan 54 casos sin aprobación (66−12), incluyendo el fallo y 53 pendientes. No convertir pendientes en bloqueos ni borrar historia CMP de V1/V2/V5. |
| API Windows V3 | 25/25 contratos actuales aprobados (18 lectura/negativos + 7 cuenta propia); históricos de hipótesis literales de búsqueda V1 preservados. | Contratos HTTP/JSON y ciclo propio, no éxito visual ni transacciones. |

**Aclaración de conteo UI:** 12 aprobados, 1 fallo de última tanda y 53 casos no ejecutados en ese corte consolidado; los dos cortes no ejecutados de V8 se incluyen en esos 53. No se asigna un resultado futuro a la investigación UI-019 ni a la siguiente tanda.

### Casos donde una correlación fuerte podría inducir a error

- M-075 permanece NO_EJECUTADO aunque UI-007 fue aprobado en Selenium V8 (sólo superficie de contacto). No completar ni enviar contacto.
- M-043 sigue BLOQUEADO por interacción no resuelta en observación guiada; M-044 aprobado por Women Dress → Men Jeans o la existencia de pruebas de categorías no equivale a corregir M-043. No repetir sin corrección.
- M-032 sigue BLOQUEADO por condición no concluyente del carrusel; la existencia de recomendaciones M-031 no prueba el avance.
- M-025/026/028 y M-085 aprobados mediante observaciones de fichas concretas; UI-019 falló comparación nombre/precio en Windows, `AssertionError` en `test_catalog.py:30`. En la evidencia privada histórica se indicó detalle Men Tshirt, Rs.400, H&M con marcadores visuales publicitarios; no quedaron valores de lista para comparar. Causa desconocida, diferencia de representación sólo hipótesis; no declarar un defecto de producto ni una resolución. UI-020/021 no se ejecutaron por `-x`. V8 `surface_catalog`: 5 aprobados (007,009,016,017,018), 1 fallo, 2 no ejecutados; 56.799 s JUnit; cierre normal de perfil corroborado. El mapa mantiene exactamente ese corte, no interpreta futuras correcciones.
- API-019–025 demuestran ciclo de identidad sintética **API**: creación, login, contraseña incorrecta, lectura, duplicado, modificación/lectura y borrado con login posterior rechazado. No acreditan M-010,011,018,019,022,023 ni flujo de formulario/direcciones (M-067/068), que necesitan sus propios pasos y oráculos.
- API-005/006/007 V2 conservan observaciones exploratorias de nombre literal y contratos aprobados. No deducir normalización de espacios o sensibilidad a mayúsculas de UI (M-039/040).

## Ficha práctica para una ejecución manual reproducible

Antes de aplicar esta hoja: seguir [plan pendiente](manual-next-safe-cases.md), [plan manual](manual-plan.md), [procedimiento privado de recuperación](private-recovery-v2.md) y [auditoría de límites stateful](ui-stateful-lanes-audit.md). Los estados nunca se cambian por completar la ficha; exigir evidencia real y una persona autorizada para decidir si el ámbito de escritura está habilitado. Un resultado incompleto no se recubre con una prueba de otra capa.

### 1. Preparación y bitácora sin datos sensibles

Registrar una fila **antes de cada caso** con: run-id no secreto, ID M, fecha UTC, navegador/versión y viewport observado, origen HTTPS de práctica, precondición verificada, política de consentimiento aplicada mediante UI normal y autorización específica, ámbito autorizado, fixture-ref opaca, IDs de producto permitidos, estado inicial, dueño de sesión confirmado, acción prevista, expected; después, actual literal saneado, enlace a evidencia sin URLs de trackers, conclusión, estado de recuperación, estado final y hora. No almacenar correo/password, nombre de persona, datos de tarjeta, cookies, tokens, HTML completo ni capturas no saneadas en esta bitácora. Para registros privados de recuperación usar sólo el mecanismo ya aprobado y protegido; jamás adjuntarlos. No usar navegador personal o perfil sincronizado. El estado inicial anónimo, perfil exclusivo y ausencia de líneas ajenas deben comprobarse: una página de inicio por sí sola no prueba aislamiento.

El orden es una única sesión serial; si hay runner, esperar confirmación de cierre. No reintentar un fallo no corregido. Un CAPTCHA, CMP sin rechazo inequívoco o consentimiento acotado aprobado, 429/5xx, timeout real, pérdida de origen o estado ajeno suspende el flujo y preserva el estado. No cambiar origen/perfil para sortear restricciones. No inventar selectores ni modificar DOM, almacenamiento o cookies.

### 2. Identidad propia y negativos, sin pagos

- Antes de probar un alta o cualquier flujo que potencialmente cree identidad, comprobar que el mecanismo privado de recuperación vigente (incluido equivalente ACL Windows, si aplica) está listo para generar y retener un registro antes del primer envío. Una verificación de permisos anterior no reemplaza el control actual del mismo proceso/identidad. Generar alias único en dominio reservado, contraseña temporal y datos ficticios; el alias real de esa fixture se queda en contexto privado. Los valores visibles en informe se sustituyen por `FIXTURE-REF`, no por valores reales. No preparar una cuenta si no se puede recuperar.
- En M-012–014/016–017/020–021, seguir las precondiciones exactas de la matriz, una prueba por vez, y registrar mensaje de validación visible y ausencia del desplazamiento de etapa o de sesión cuando corresponda. Para alta, incluso una primera etapa supuestamente no persistente puede sorprender: marcar intento antes de enviar y mantener registro si no se puede descartar efecto. No presionar `Create Account` en escenarios no previstos. Si se avanzó inesperadamente, detener sin hacer pasos extra.
- M-015 observa valores precargados en segunda etapa, sin finalizar alta. No presumir persistencia inexistente; retener registro si hay duda. M-010 y M-023 exigen confirmación explícita de creación/eliminación propia y login posterior rechazado donde el caso lo especifica. Cerrar sesión antes de negativos sobre fixture existente; nunca probar correos de terceros. En M-011 duplicado usar exclusivamente fixture propia; si inesperadamente acepta otra cuenta, detener.
- M-018,019,022 requiere verificar identidad y estado anónimo/autenticado según cada caso. Un banner de éxito sin identidad coincidente o un correo desconocido no habilita borrado. Comparar elementos propios únicamente en entorno privado, publicar sólo coincidencia o diferencia.

### 3. Carrito propio anónimo (M-050–063) y límites de cantidad

Con perfil aislado y ámbito permitido, comprobar carrito vacío por UI real. Elegir A y B de tarjetas visibles y fijar sus IDs/productos y precio unitario observado en bitácora **antes** de cualquier agregar. Cada caso debe empezar con las líneas exigidas por su precondición. Para M-052 comprobar cantidad cuatro y `4 × precio unitario`; para M-051 registrar las dos líneas y subtotales separados; para M-057 sumar unidades del mismo ID, describir política de representación. No asumir números de catálogo de una ejecución anterior. En M-058 borrar sólo B; M-059 sólo A; comprobar que restante está intacto. Si se observa una línea no prevista, no tocarla ni continuar. No usar lectura de storage como atajo. El caso M-063 depende de identidad propia y de un estado de carrito comprobado tras login, y hereda las reglas de recuperación.

Al finalizar cada caso, si el sitio y sesión son inequívocamente sanos, quitar exclusivamente líneas propias previamente identificadas mediante UI ordinaria, comprobar texto de carrito vacío y ausencia de líneas; mantener recursos privados si no se demuestra. No contar estos pasos de limpieza como nuevas pruebas. M-054–056 no autorizan agregar unidades inválidas sin acordar oráculo y recuperación; documentar qué comportamiento se observa en campo (rechazo/normalización/aceptación) sin calificarlo automáticamente. Asimismo M-039/040 no son defectos sin una regla de búsqueda acordada. No usar datos de prueba como inyección ni exceder cantidad razonable.

### 4. Invitación de autenticación y revisión de pedido, sin transacción

Sólo si el ámbito de revisión está explícitamente aprobado e identidad/carrito están comprobados: M-064/065 se limita a invitación login de invitado y su cierre; M-066–073 se limitan a observar resumen/direcciones propias simuladas y comparación aritmética. No seguir si aparece pago u orden imprevista. En M-069 calcular total esperado `2 × p_A + p_B`; comparar línea y suma visibles. M-070 escribe comentario ficticio en campo local, **no** lo presenta. Nunca usar `Place Order`, introducir pago, confirmar compra, enviar contacto/reseña/suscripción/newsletter, adjuntar archivo, ni generar factura. La ruta puede tener título Checkout aunque sea simple carrito; identificar pantalla por elementos reales y URL. UI-065 futuro no equivale a autorización de avanzar a pago, mantener excluido cualquier paso que genere una orden. La prueba manual termina antes de pagar o presentar pedido aunque otro escenario documental proponga avanzar.

### 5. Confirmación de retiro y salida de la sesión

| Situación | Acción segura | Resultado necesario antes de retirar datos privados/avanzar |
|---|---|---|
| No hubo intento de persistencia, comprobado con pasos y estado final | Cerrar navegador normalmente. | Estado anónimo y sin operaciones propias pendientes; si se preparó registro, retirar sólo conforme al procedimiento aprobado. |
| Cuenta propia verificada activa | Limpiar carrito propio, cerrar sesión si corresponde y eliminar únicamente la ficha propia por el mecanismo autorizado, con confirmación de inexistencia. | Si la UI confirma borrado pero la verificación de negocio falta, mantener registro y HOLD; no presumir borrado. |
| Alta o borrado incierto, sesión desconocida o petición sin respuesta | Parar; conservar registro privado y checkpoint; informar sin secretos. | Sólo recuperación explícitamente aprobada en estado saludable; no otro DELETE ni otra identidad por sustitución silenciosa. |
| Queda carrito propio sin limpiar | Preservar evidencia saneada de líneas conocidas y estado no verificado; no tocar ajeno. | Confirmar líneas propias y retorno a vacío mediante mecanismo permitido antes de marcar limpieza. |
| Capacidad o autorización ausente | No iniciar. | NO_EJECUTADO; no sumar a aprobados ni fallidos. |

Una vez concluida y acreditada limpieza, cerrar normalmente y comprobar proceso/perfil temporal retirado por vía soportada. La cuenta propia probada por API anteriormente tuvo eliminación confirmada; este procedimiento no afirma que exista limpieza UI validada ni nuevas cuentas. Un bloqueo registrado no autoriza a abandonar recursos sin seguimiento. Mantener el ID de prueba y su resultado futuro separado de las observaciones históricas, con una evidencia nueva fechada.
