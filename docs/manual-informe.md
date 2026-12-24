# Informe de calidad — componente manual (V5)

**Fecha:** 23/12/2026 UTC. Diseño y observación funcional guiada del sitio público de práctica. No equivale a ejecución humana manual ni incluye resultados Selenium, API, SQLite o CI.

| Métrica | Valor |
|---|---:|
| Casos diseñados únicos | 86 |
| Objetivo de diseño | 80 |
| Cumplimiento de objetivo de diseño | 107,5 % |
| Objetivos completados y aprobados | 43 |
| Intentos bloqueados sin aserción final | 2 |
| Fallidos | 0 |
| No ejecutados | 41 |
| Cobertura de ejecución completada | 50,00 % |
| Cobertura intentada | 52,33 % (45/86) |
| Aprobación sobre completados | 100 % (43/43) |
| Aprobación sobre intentados | 95,56 % (43/45) |
| Defectos confirmados del producto | 0 |

## Evidencias y separación de sesiones

- [Informe V1 histórico](manual-informe-v1.md): diez objetivos observados aprobados durante un recorrido de cinco pantallas; no diez sesiones separadas.
- [Delta V2](../manual/manual-delta-v2.csv) y [observaciones V2](../manual/evidencias/observacion-readonly-v2-2026-12-23.md): cinco objetivos nuevos aprobados en un recorrido serial (búsqueda exacta/fragmento/sin resultado/cambio de consulta, y expansión Women). M-043 bloqueado por timeout del selector aunque Tops se observó en la interfaz; no se verificó destino ni se atribuye defecto.
- [Delta V3](../manual/manual-delta-v3.csv) y [observaciones V3](../manual/evidencias/observacion-readonly-v3-2026-12-23.md): 14 aprobados nuevos, un intento M-032 bloqueado por resultado condicional no concluyente del carrusel, sin defecto confirmado. Intervalo de control 22:32:05–22:35:46 UTC incluye lectura previa y cierre; no cronómetro individual.
- [Delta V4](../manual/manual-delta-v4.csv) y [observaciones V4](../manual/evidencias/observacion-readonly-v4-2026-12-23.md): 13 objetivos nuevos aprobados, ninguna mutación, ningún bloqueo nuevo. Cierre del navegador 22:44:39.010 UTC; inicio no medido, sin inventar duración. M-075 y M-082 no iniciados por limitaciones de alcance/capacidad. M-043 continúa bloqueado.
- [Delta V5](../manual/manual-delta-v5.csv) y [observaciones V5](../manual/evidencias/observacion-readonly-v5-2026-12-23.md): M-075 aprobado en alcance de superficie visible sin envío, sin contacto ni verificación backend/ticket. Cierre 23:32:06.617 UTC, duración no medida. [Informe V4 histórico](manual-informe-v4.md).
- [Informe V3 histórico](manual-informe-v3.md) y [Informe V2 histórico](manual-informe-v2.md) conserva sus cifras y observaciones.
- [Matriz consolidada](../manual/casos.csv) y [trazabilidad](../manual/trazabilidad.csv), [métricas](../manual/metricas.json). V1, V2 y V3 conservados sin cambios en los CSV y JSON versionados.
- Ventanas aproximadas 21:33–21:40 UTC V1, 22:05–22:07 UTC V2; sin cronometraje individual. No se repitieron casos V1 aprobados para acumular resultados.

## Decisión

No emitir certificación de toda la aplicación. Mantener separados el bloqueo de interacción M-043 y la observación no concluyente M-032 y las observaciones publicitarias recuperables. No se hicieron compras, altas, login, envíos de formularios ni entrega de datos personales en estos recorridos. Permanecen 41 casos pendientes y dos intentos bloqueados; abordar los P1 primero cuando la interacción sea segura, siguiendo el [plan de 41 pendientes clasificados por riesgo](manual-next-safe-cases.md). Actualizar estados sólo después de evidencia real.
