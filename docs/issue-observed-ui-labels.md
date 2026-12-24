# Candidato de incidencia: inconsistencia de etiqueta visible entre catálogo/búsqueda y detalle

**ID interno:** AE-OBS-UI-006/008/009 · **Estado:** discrepancia reproducida; causa/atribución pendientes (no ticket externo).  
**Prioridad propuesta:** P2, impacto potencial de comprensión y selección del producto; no se observó pérdida económica ni compra.  
**Entorno medido:** Windows, Python 3.13.17, Selenium 4.35.0, Chrome 159.0.8154.113, ChromeDriver 159.0.8154.112, perfil QA nuevo por cada lote, consentimiento explícito sólo en ese perfil. El navegador se cerró normalmente y se retiró cada perfil.

## Esperado

La etiqueta visible del producto/listado y la etiqueta visible de su detalle deben corresponder exactamente según el oráculo del portfolio; el enlace seleccionado debe conducir a la ruta del producto y el precio debe coincidir. La búsqueda por producto nominal espera que el resultado contenga ese nombre visible completo (comparación casefold exacta). Esta igualdad estricta es una expectativa propia del caso de prueba, no una cita textual de un contrato de producto que prohíba todo texto adicional.

## Reproducción propuesta de sólo lectura

1. Abrir la portada HTTPS de práctica en perfil temporal QA con autorización de lectura. No usar sesión de una cuenta real ni aceptar privacidad por defecto.
2. Entrar a catálogo, identificar la tarjeta del producto asociado con `/product_details/2`. Leer nombre visible, precio y enlace asociados a la misma tarjeta.
3. Abrir por el enlace visible normal. Leer nombre y precio visibles del detalle y comprobar ruta.
4. Si hay una futura regresión legítimamente autorizada, repetir el mismo **tipo** de observación para producto 4, o búsqueda de Men Tshirt y Sleeveless Dress, sin accionar carrito/formularios. Las evidencias ya obtenidas no se repiten para aumentar cobertura.

## Evidencia real conservada

| Caso | Esperado / observado | Resultado de la aserción |
|---|---|---|
| UI019 V8 A | Primera comparación lista/detalle falló; no se registró cuál de nombre/precio ni las dos cadenas. | FAIL — histórico, no inferir valores. |
| UI019 V9 (diagnóstico focal) | Lista `Men  TshirtMen's T-Shirts` vs detalle `Men  Tshirt`; ambas rutas `/product_details/2`, precios 400 iguales. | FAIL reproducido, asociación y precio iguales; nombre no. [Evidencia](../evidence/windows-ui019-v9/README.md) |
| UI021 V10 | Lista `Stylish DressWomen's Clothing` vs detalle `Stylish  Dress`; ambas rutas `/product_details/4`, precios 1500 iguales. | FAIL, distinto producto. [Evidencia](../evidence/windows-ui-detail-pending-v10/README.md) |
| UI025 V9C | Búsqueda esperada Men Tshirt; un resultado ruta `/product_details/2`, etiqueta `Men  TshirtMen's T-Shirts`, coincidencias exactas 0. | FAIL por etiqueta, ruta relevante observada. [Evidencia](../evidence/windows-ui-search-v9c/README.md) |
| UI026 V10C | Búsqueda esperada Sleeveless Dress; un resultado ruta `/product_details/3`, etiqueta `Sleeveless DressWomen's Clothing`, coincidencias exactas 0. | FAIL por etiqueta, ruta relevante observada. [Evidencia](../evidence/windows-ui-search-pending-v10c/README.md) |

La hipótesis de contenido adicional asociado a un anuncio/enlace inline es plausible, no probada. No se manipuló DOM, no se borraron tokens/sufijos para obtener aprobaciones, ni se cambió igualdad exacta de nombres. El diagnóstico de contenido público quedó acotado a ruta de producto, cientos de caracteres máximos y precio numérico; no se publican capturas privadas ni datos de perfil.

**Criterio para cerrar:** confirmar el comportamiento acordado por quien mantiene la aplicación y reproducirlo en un entorno autorizado bajo un criterio explícito de qué constituye etiqueta principal (incluida la interacción de contenido externo si corresponde). Si la respuesta esperada es distinta, versionar el oráculo con justificación; no convertir retroactivamente los cuatro fallos actuales en éxitos. No enviar ticket a terceros sin autorización. No abrir otra sesión de prueba sólo por este informe.
