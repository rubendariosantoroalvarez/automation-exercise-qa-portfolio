# Plan de pruebas manuales: Automation Exercise

**Versión:** 1.0 — 23/12/2026  
**Sistema bajo prueba:** https://automationexercise.com/ (sitio público de entrenamiento).  
**Propósito:** evaluar flujos de e-commerce desde la perspectiva del usuario y construir un conjunto de pruebas reproducible de portfolio QA.

## Objetivo y alcance

- Navegación, registro y autenticación con cuentas temporales de prueba, catálogo, búsqueda, filtros, carrito y revisión de checkout.
- Integración entre pantallas (identidad, producto, precio, cantidad, totales y conservación del carrito).
- Regresión básica, pruebas exploratorias de usabilidad, validación de entradas positivas y negativas acotadas.
- Observación de formularios de contacto, suscripción y reseña sin envío.
- No se prueba una pasarela, pago, compra real, factura posterior al pago ni comunicación externa. Detener checkout **antes de presentar la orden**. No usar tarjetas reales, cuentas ajenas, documentos personales, fuzzing, carga, endpoints internos ni manipulación de controles. No afirmar cumplimiento de seguridad o accesibilidad.

## Fuentes y oráculos

- [Escenarios publicados por la plataforma](https://automationexercise.com/test_cases): referencias D01 a D26 corresponden a su numeración, no a nuestros identificadores. Se adaptan los pasos a pruebas seguras y no se copian instrucciones literalmente.
- [Contrato de API para práctica](https://automationexercise.com/api_list): referencia del proyecto para contrastar la capa API, no ejecución manual ni acceso a base de datos real.
- `P`: criterio propuesto de aceptación o exploración; no representa un requisito contractual del proveedor. Si la aplicación difiere en una regla no documentada, registrar hipótesis y confirmar criterio antes de etiquetar defecto.

## Artefactos y convenciones

- [Catálogo de 86 casos](../manual/casos.csv): ID M-001…M-086, requisito, prioridad P1/P2/P3, técnica, precondiciones, pasos, resultado esperado (oráculo), resultado real, estado y evidencia.
- [Matriz de trazabilidad](../manual/trazabilidad.csv): cobertura por 9 requisitos. Los rangos UI son **familias candidatas** y no demuestran correspondencia 1:1, ejecución automatizada ni cobertura de código.
- [Registro de evidencia](../manual/evidencias/observacion-2026-12-23.md) y [métricas](../manual/metricas.json): observaciones ejecutadas y límites.
- [Formato Jira](../manual/defecto-jira.md), [charters exploratorios](../manual/charters-exploratorios.md).

## Estrategia

| Nivel/técnica | Aplicación | Ejemplo identificable |
|---|---|---|
| Smoke | Verificar condición mínima de entrada antes de profundizar | M-001/M-002 |
| Funcional | Comparar UI contra comportamiento esperado documentado | M-025, M-058 |
| Integración | Asegurar coherencia de datos entre interfaces | M-026, M-067 |
| E2E seguro | Recorrido de cuenta propia y revisión de pedido, sin transacción final | M-071, M-073 |
| Regresión | Revisar flujos de identidad, carrito y navegación después de un cambio | M-022, M-062 |
| Particiones de equivalencia | Correo válido, inválido y vacío; credenciales correctas o no; término presente/ausente | M-011–014, M-018–022, M-034–036 |
| Valores límite | Longitud 0 y 1 en campos; cantidades 0→1, 1→0, negativas y no enteras | M-013–014, M-037–038, M-053–056, M-059 |
| Tabla de decisión | Anónimo/autenticado × carrito vacío/con artículos | M-064, M-066, M-074 |
| Transición de estado | Añadir, eliminar, autenticarse, salir; verificar continuidad | M-022, M-057–063 |

Los límites superiores no publicados no se inventan ni se intentan cantidades masivas. La matriz incorpora hipótesis de validación local explícitas (por ejemplo, cantidad positiva entera); investigar discrepancias sin convertirlas en fallo confirmado de un requisito inexistente.

### Tabla de decisión: checkout seguro

| Estado | Carrito | Resultado esperado antes de orden | Caso |
|---|---|---|---|
| Sin sesión | Vacío | Carrito vacío, no iniciar revisión | M-074 |
| Sin sesión | Con artículos | Solicitud de login/registro | M-064 |
| Autenticado (fixture propia) | Con artículos | Resumen y domicilio de fixture | M-066 |
| Autenticado (fixture propia) | Vacío | Carrito vacío sin iniciar revisión | M-074 (repetición planificada en ambas sesiones, no aumenta conteo base) |

## Ambiente y datos

- Navegador independiente, resolución registrada al ejecutar. En ejecución inicial se usó Chrome remoto en nube; no se afirma cobertura Firefox/móvil.
- A y B: artículos distintos actuales. Antes de probar, capturar identidad desde tarjeta; para búsquedas, seleccionar términos realmente presentes. Los precios no se fijan en el test excepto evidencia observada.
- QA_EMAIL = identificador único bajo un dominio de ejemplo reservado (por ejemplo, `portfolio.qa.<id>@example.com`); contraseña generada para la sesión, no guardada en repositorio. QA_NAME, nombre y domicilio completamente ficticios. No disparar correos ni suscripciones.
- Para escenarios que requieren estado, criar y eliminar **sólo** las cuentas temporales propias por métodos publicados; comprobar limpieza y dejar constancia. Sin datos reales, nunca probar cuentas de terceros. Si no existe fixture propia, marcar BLOQUEADO y no improvisar credenciales.
- No ejecutar formularios de contacto, reseña ni suscripción más allá de inspección de la interfaz.
- Esperar que el entorno esté libre; ejecución serial, un flujo cada vez, pequeños lotes, detener ante rate limit/error persistente, sin pruebas de carga ni repetición indefinida. No deshabilitar mecanismos del sitio.
- QA SQL usa laboratorio local, no bases del servicio.

## Prioridad de ejecución

P1 crítica para decisiones de release (registro, identidad, catálogo, cantidades, carrito y checkout). P2 relevante para continuidad funcional. P3 exploratoria/usabilidad. La prioridad de **caso** es urgencia de ejecución; no equivale automáticamente a severidad de un defecto.

Orden de regresión mínimo: portada → catálogo → ficha → carrito vacío → agregar/eliminar → login de fixture propia → revisión segura y limpieza. Después negativos, categorías, marcas, búsquedas, variantes y exploratorio. Si smoke falla, detener bloque dependiente y no contar posteriores como fallados.

## Entrada, salida y reporte

**Entrada:** entorno disponible sin desafíos de acceso, oráculo identificado, datos autorizados preparados, herramientas operativas y evidencia activa.  
**Salida:** objetivos críticos ejecutados con evidencia, defectos críticos tratados, limpieza de datos propios comprobada y riesgos restantes registrados. Si existe una limitación de entorno, publicar estado pendiente sin afirmar aprobación general.

Estados:
- NO_EJECUTADO: diseñado, sin evidencia.
- APROBADO_OBSERVADO: oráculo satisfecho en recorrido guiado de UI, sin afirmar ejecución humana.
- FALLIDO: oráculo reproducible incumplido con evidencia, separar fallos de terceros.
- BLOQUEADO: dependencia impide ejecutar; indicar motivo y próximo paso.
- NO_APLICA: condición de escenario no presente; no sumar como aprobado.

Métricas: ejecución = objetivos ejecutados / diseñada; aprobación = aprobados / ejecutados, no sobre suite total; los bloqueados se informan aparte. Un objetivo evaluado en recorrido común se distingue de una sesión única. No generar defectos, tiempos ni resultados no observados.

## Riesgos

| Riesgo | Consecuencia | Mitigación |
|---|---|---|
| Publicidad, contenido y catálogo cambiantes | Falsos negativos | Esperas explícitas; cerrar intersticial por control visible; identificar productos dinámicamente; no afirmar bug si falla anuncio |
| Estado residual de carrito/cuenta | Contaminación de casos | Aislar sesión y datos; limpiar sólo propios; registrar cierre |
| Diferencia entre status HTTP y respuesta funcional | Diagnóstico erróneo | Guardar ambos; basarse en contrato documentado |
| Oráculo no explicitado para negativos | Ticket inválido | Requisito P marcado hipótesis; confirmar antes de severidad |
| Red o limitación de herramienta | Falta evidencia | Clasificar bloqueo; no inventar resultado ni forzar |
| Confirmación de órdenes | Riesgo de compra | Detención antes de presentar orden; sin pagos |
