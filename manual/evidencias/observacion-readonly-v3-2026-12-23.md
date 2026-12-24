# Observación funcional guiada V3 — filtros, fichas y navegación

**Fecha:** 2026-12-23 UTC. Lecturas de reloj antes y después del recorrido: 22:32:05 y 22:35:46 UTC, respectivamente (intervalo de control 3 min 41 s, incluye lectura previa de matriz y cierre; no cronómetro individual de cada prueba).  
**Entorno:** navegador Chrome de nube, nueva sesión de navegación anónima, origen público HTTPS de práctica. Observación guiada en navegador, **no ejecución manual humana ni Selenium/Pytest**. Evidencia: resumen sanitizado del árbol accesible y observaciones visuales reales; sin URLs de anuncios, cookies, tokens, datos de otras personas o archivos de captura publicados.

## Alcance

Un recorrido serial por catálogo general, grupos de marca, dos fichas, portada y documentación de API. Sólo controles de navegación, filtros sin escritura de datos de cuenta, capturas de vista, desplazamiento y flecha de carrusel. No login, alta, suscripción, reseña, contacto, carrito, checkout, compra ni llamada API directa. No consentimiento publicitario ni modificación de DOM. Tres intersticiales de publicidad se cerraron únicamente por su botón explícito; en una ficha se cerró una superposición informativa visible mediante su X. El navegador se cerró al finalizar. No se repitieron M-001–004, M-024–027, M-034–036, M-041–042, M-049, M-076 como casos adicionales; M-043 seguía bloqueado y no se reintentó.

## Evidencias verificadas

| Evidencia | Acción observada | URL pública | Hechos / oráculo |
|---|---|---|---|
| E-V3-01 | Abrir catálogo y seleccionar Polo en lista de marcas; cerrar anuncio explícito | https://automationexercise.com/brand_products/Polo | Encabezado de Grupo Polo. Indicador Polo (6). Seis artículos enlazados a IDs de detalle 1,8,29,30,33,37: Blue Top, Fancy Green Top, Green Side Placket Detail T-Shirt, Premium Polo T-Shirts, Soft Stretch Jeans, Grunt Blue Slim Fit Jeans. Contador coincide 6/6. M-045, M-047. |
| E-V3-02 | Abrir Fancy Green Top desde grupo Polo | https://automationexercise.com/product_details/8 | Ficha con Fancy Green Top, Rs.700, Women > Tops, cantidad 1, In Stock, New, Polo en vista accesible. Imagen de prenda verde distinguible. Una superposición informativa temporal ocultó parte de los textos; después del cierre mediante X explícita, nombre, importe, cantidad, disponibilidad e imagen se observaron simultáneamente legibles. Etiqueta Quantity y acción Add to cart discernibles; sin ensayo WCAG. M-029, M-045, M-081, M-085, M-086 y origen A de M-028. |
| E-V3-03 | Volver por historial a grupo Polo, seleccionar H&M, abrir Men Tshirt | https://automationexercise.com/brand_products/H&M y https://automationexercise.com/product_details/2 | Encabezado de H&M, cinco enlaces de producto IDs 2,6,28,31,35. Tarjeta Men Tshirt Rs.400; ficha Men Tshirt Rs.400, Men > Tshirts, qty1, H&M. Ficha B se distingue de A y corresponde a tarjeta; no se conserva etiqueta anterior como encabezado de grupo. M-028, M-046, M-085. |
| E-V3-04 | Volver a grupo H&M y pulsar Products del encabezado; cerrar anuncio explícito | https://automationexercise.com/products | Ruta general, All Products, campo búsqueda y tarjeta Blue Top entre las disponibles, fuera del grupo H&M anterior. M-048. |
| E-V3-05 | Pulsar logotipo desde catálogo | https://automationexercise.com/ | Título y ruta de portada, encabezado de catálogo destacado y tarjetas de productos. M-005. |
| E-V3-06 | Desplazar portada al área recomendada; reconocer tarjetas y pulsar flecha derecha una vez | https://automationexercise.com/ | Captura muestra Recommended Items y Stylish Dress, Winter Top, Summer White Top con acción Add to cart (no pulsada). Después de flecha, mismos tres artículos visibles; no se comprobó segundo conjunto disponible. M-031 APROBADO; M-032 BLOQUEADO por resultado condicional no concluyente. |
| E-V3-07 | Desplazar al pie y pulsar control de retorno arriba | https://automationexercise.com/ | Captura del pie con sección Subscription, campo email vacío, botón de envío (no usado); flecha de retorno. Tras pulsar, captura de logo, cabecera y zona inicial con scroll arriba. M-077, M-008. |
| E-V3-08 | Seleccionar API Testing desde portada, desplegar escenario 5 y cerrar anuncio explícito | https://automationexercise.com/api_list | Página de documentación, rutas y métodos. Detalle del escenario lista /api/searchProduct, POST y parámetro search_product. No se ejecutó API en esta sesión. El anuncio añadió fragmento temporal a URL, no se cambió ruta base. M-007. |

## Resultado del incremento

- Nuevos objetivos comprobados: **14 aprobados por observación** (M-005, M-007, M-008, M-028, M-029, M-031, M-045–M-048, M-077, M-081, M-085, M-086).
- **1 bloqueado por evidencia insuficiente** (M-032, carrusel): se observó la flecha y se accionó, pero el mismo conjunto siguió visible; no se comprobó la existencia de otro conjunto ni transición. No se clasifica como defecto del producto, ni se afirma timeout/denegación; no se repitió.
- No se detectaron defectos confirmados del producto en este recorrido. La publicidad/superposición temporal no se contabiliza como caso adicional ni defecto.
- No se ejecutaron los demás casos. Los resultados detallados para fusionar están en [manual-delta-v3.csv](../manual-delta-v3.csv). La matriz anterior y sus métricas se preservan hasta su integración.
