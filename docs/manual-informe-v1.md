# Informe de calidad — componente manual

Fecha: 23/12/2026 (UTC). Alcance exclusivo: diseño de casos M-xxx y observación funcional guiada del sitio público de práctica. No incluye resultados Selenium, API, SQLite ni CI, que se reportan por separado.

## Resumen medido

| Métrica | Valor |
|---|---:|
| Casos diseñados, únicos | 86 |
| Objetivo de diseño | 80 |
| Cumplimiento del objetivo de diseño | 107,5 % |
| Casos evaluados en observación guiada | 10 |
| Aprobados dentro de los evaluados | 10 |
| Fallidos | 0 |
| Bloqueados | 0 |
| No ejecutados | 76 |
| Cobertura de ejecución de matriz | 11,63 % |
| Aprobación, sólo evaluados | 100 % (10/10) |
| Defectos confirmados | 0 |
| Observaciones de riesgo de entorno | 1 |

Los diez resultados se verificaron en un solo recorrido por cinco pantallas; no diez sesiones separadas. Fueron observaciones mediante un navegador, no ejecución humana manual. No existió una medición cronometrada de tiempo por caso; no se atribuyen minutos de ejecución ficticios. El trabajo inicial de observación y diseño ocurrió en la ventana aproximada 21:33–21:40 UTC. [Registro](../manual/evidencias/observacion-2026-12-23.md).

## Cobertura por requisito

La matriz abarca navegación, cuenta, catálogo, búsqueda, filtros, carrito, revisión de pedido, formularios públicos sin envío y usabilidad. La cobertura de **diseño** no equivale a cobertura de **ejecución**. El 11,63 % descrito es sobre casos manuales, no código ni totalidad de los requerimientos del sistema.

El recorrido real cubrió navegación, publicidad recuperable, presencia de tarjetas y ficha, consistencia de nombre y precio, cantidad inicial, carrito vacío y disponibilidad de la interfaz de reseña sin envío. No hubo pagos, compra, alta/login ni modificación de datos a través de estas observaciones.

## Riesgo y decisión

**No emitir certificación de calidad de toda la aplicación.** Diez objetivos aprobaron, pero quedan setenta y seis pendientes, incluidos los flujos críticos de cuenta y carrito con datos. Un anuncio cerrable se registró como OBS-01, no como defecto confirmado. La prioridad siguiente de QA manual es ejecutar smoke/regresión P1 con fixtures propios y revisión segura, detener antes de presentar orden. Después completar negativos, filtros y exploratorio.

Para una revisión real, actualizar fecha, resultado observado, estado, evidencia y defectos asociados en los CSV; recalcular métricas sólo a partir de resultados verificables. No reemplazar los no ejecutados por aprobados sin pruebas.
