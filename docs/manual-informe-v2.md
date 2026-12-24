# Informe de calidad — componente manual (V2)

**Fecha:** 23/12/2026 UTC. Diseño y observación funcional guiada del sitio público de práctica. No equivale a ejecución humana manual ni incluye resultados Selenium, API, SQLite o CI.

| Métrica | Valor |
|---|---:|
| Casos diseñados únicos | 86 |
| Objetivo de diseño | 80 |
| Cumplimiento de objetivo de diseño | 107,5 % |
| Objetivos completados y aprobados | 15 |
| Intentos bloqueados sin aserción final | 1 |
| Fallidos | 0 |
| No ejecutados | 70 |
| Cobertura de ejecución completada | 17,44 % |
| Cobertura intentada | 18,60 % (16/86) |
| Aprobación sobre completados | 100 % (15/15) |
| Aprobación sobre intentados | 93,75 % (15/16) |
| Defectos confirmados del producto | 0 |

## Evidencias y separación de sesiones

- [Informe V1 histórico](manual-informe-v1.md): diez objetivos observados aprobados durante un recorrido de cinco pantallas; no diez sesiones separadas.
- [Delta V2](../manual/manual-delta-v2.csv) y [observaciones V2](../manual/evidencias/observacion-readonly-v2-2026-12-23.md): cinco objetivos nuevos aprobados en un recorrido serial (búsqueda exacta/fragmento/sin resultado/cambio de consulta, y expansión Women). M-043 bloqueado por timeout del selector aunque Tops se observó en la interfaz; no se verificó destino ni se atribuye defecto.
- [Matriz consolidada](../manual/casos.csv) y [trazabilidad](../manual/trazabilidad.csv), [métricas](../manual/metricas.json). V1 conservado sin cambios en casos-v1.csv, trazabilidad-v1.csv y metricas-v1.json.
- Ventanas aproximadas 21:33–21:40 UTC V1, 22:05–22:07 UTC V2; sin cronometraje individual. No se repitieron casos V1 aprobados para acumular resultados.

## Decisión

No emitir certificación de toda la aplicación. Mantener separado el bloqueo de interacción del caso M-043 y las observaciones publicitarias recuperables. No se hicieron compras, altas, login, envíos de formularios ni entrega de datos personales en estos recorridos. Permanecen 70 casos pendientes y un intento bloqueado; abordar los P1 primero cuando la interacción sea segura. Actualizar estados sólo después de evidencia real.
