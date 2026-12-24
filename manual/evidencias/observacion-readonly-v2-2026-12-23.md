# Observación funcional guiada V2 — catálogo y filtros

**Fecha:** 2026-12-23 UTC (ventana aproximada 22:05–22:07 UTC).  
**Entorno:** navegador Chrome remoto, sesión anónima, origen público HTTPS de práctica. No es una sesión humana manual ni una ejecución Selenium/Pytest; son observaciones guiadas con navegador real. Los resultados se vinculan a objetivos distintos de la matriz existente. Se registran solamente hechos visibles y extractos sanitizados, sin cookies, URLs de anuncios, tokens, datos personales ni archivos de captura publicados.

## Alcance y límites

Un solo recorrido serial: catálogo general, tres consultas públicas y acordeón de categorías. No se inició sesión, creó cuenta, añadió artículos, presentó orden, hizo compra ni se enviaron formularios de contacto, reseña o suscripción. No se otorgó consentimiento de datos publicitarios. Se usó exclusivamente el botón visible **Close ad** ante un intersticial; no se manipuló DOM ni se anuló el control publicitario.

| Evidencia | Acción observada y resultado | URL pública | Casos |
|---|---|---|---|
| E-V2-01 | Desde el catálogo se introdujo **Blue Top** y se pulsó buscar. El encabezado de resultados apareció con una tarjeta Blue Top, Rs. 500, enlace al detalle ID 1. | https://automationexercise.com/products?search=Blue%20Top | M-034, M-041 (paso inicial) |
| E-V2-02 | Se reemplazó la consulta por **Jeans**; el valor se verificó en el campo antes de pulsar buscar. El resultado mostró Soft Stretch Jeans (Rs.799), Regular Fit Straight Jeans (Rs.1200), Grunt Blue Slim Fit Jeans (Rs.1400). No se conservó Blue Top. Se mantuvo el encabezado genérico de resultados. | https://automationexercise.com/products?search=Jeans | M-035, M-041 |
| E-V2-03 | Se ingresó **qa-no-match-98765**, una única consulta negativa. El resultado presentó encabezado seguido directamente por pie de página sin tarjetas; campo y botón seguían disponibles para una nueva consulta. | https://automationexercise.com/products?search=qa-no-match-98765 | M-036 |
| E-V2-04 | Se pulsó Women; apareció publicidad con control de cierre explícito. Al cerrar, una captura visual mostró Women desplegada y opciones Dress, Tops, Saree. En el árbol accesible figuraban los enlaces de subcategoría. | Ruta de búsqueda anterior; el anuncio añadió un fragmento temporal. | M-042 |
| E-V2-05 | Se intentó seleccionar Tops, visible en la captura y árbol accesible previos. El locator semántico exacto devolvió **Playwright selector deadline exceeded**, diagnóstico no_matches, matchCount=0. Se aplicó la regla de parada y no se reintentó ni navegó por una ruta alternativa. | Destino de categoría no verificado. | M-043 BLOQUEADO |

## Resultado del incremento

- Nuevos objetivos comprobados por evidencia: **5 aprobados** (M-034, M-035, M-036, M-041, M-042).
- Intento bloqueado por interacción de la herramienta: **1** (M-043), sin aserción funcional completa.
- No se observaron defectos confirmados del producto.
- Se preservan las diez observaciones V1. Los casos de marca y demás categorías permanecen pendientes; no se los da por ejecutados. No se ejecutó nuevamente un caso ya aprobado con fines de conteo.
- La diferencia entre la accesibilidad/captura visible y el selector que no encontró Tops impidió completar la prueba en esta sesión. Es una limitación de interacción observada, no evidencia de bloqueo anti-bot ni incumplimiento del sitio. No se declara causa raíz.
- No hubo transmisión de datos personales, transacciones ni cambios en el servicio aparte de las consultas públicas del catálogo.
- Los resultados detallados para fusionar están en [manual-delta-v2.csv](../manual-delta-v2.csv). No se modifican las métricas V1 desde este delta; el informe integrado debe mantener estados y denominadores separados.

