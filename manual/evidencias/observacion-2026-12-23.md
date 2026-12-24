# Registro de observación guiada en navegador — 23/12/2026

**Entorno:** navegador Chrome de nube; interfaz pública de Automation Exercise; fecha UTC 2026-12-23, durante la primera revisión del proyecto (antes de las 21:37 UTC). Una sesión de navegación, sin credenciales del usuario, sin login, sin compra, sin envío de formularios, sin añadir productos. Ninguna intervención sobre el servicio fuera de sus controles visibles.

**Naturaleza de evidencia:** transcripción resumida de las salidas efectivamente observadas en el árbol de accesibilidad y, para E-02, inspección visual del intersticial. No son logs HTTP, HAR, capturas publicadas ni resultados Selenium. No se conservó un archivo de captura de pantalla; se registran los hechos de UI y pasos realizados para reproducirlos. Un recorrido aporta evidencia a varios objetivos distintos. No se atribuye ejecución humana.

| Evidencia | Acción efectivamente realizada | URL de destino | Observaciones |
|---|---|---|---|
| E-01 | Abrir inicio | https://automationexercise.com/ | Título de sitio; encabezado que identifica práctica; enlaces a catálogo y carrito. |
| E-02 | Seleccionar Products desde inicio; apareció publicidad a pantalla completa; cerrar con botón visible | https://automationexercise.com/products | URL inicial del anuncio terminó en `#google_vignette`; botón de cierre disponible. Después, catálogo correcto; Blue Top Rs. 500 (detalle /1) y Men Tshirt Rs. 400 (detalle /2). |
| E-03 | Abrir el enlace de detalle /1 desde catálogo | https://automationexercise.com/product_details/1 | Blue Top; Women > Tops; Rs.500; disponible, nuevo, Polo. Cantidad inicial 1. Área de reseña con campos de nombre, email y texto más acción de envío; no se usó. |
| E-04 | Seleccionar Cart desde ficha | https://automationexercise.com/view_cart | Estado vacío y enlace al catálogo. Ningún producto se agregó anteriormente en esta sesión. |
| E-05 | Seleccionar Test Cases desde carrito | https://automationexercise.com/test_cases | Título de escenarios y enlaces a casos oficiales. |

## Resultado

- Diez objetivos comprobados por evidencia compartida: M-001–004, M-024–027, M-049, M-076.
- Todos coincidieron con el oráculo del caso correspondiente.
- No se detectaron defectos confirmados en ese recorrido. Es un resultado acotado: no implica que la aplicación sea libre de errores.
- Riesgo de entorno **OBS-01**: publicidad intersticial transitoria al entrar en catálogo. Se pudo cerrar y se reanudó la navegación. No se abre ticket de defecto del producto porque no se verificó un fallo persistente ni existiría un requisito que prohíba publicidad. Es relevante al automatizar: manejar sólo el control conocido y esperar su desaparición. Si no se puede descartar, clasificar como impedimento de entorno, no como fallo funcional inventado.
- No se ejecutó el resto de la matriz. No hubo observaciones de compra, alta/login, gestión de carritos con datos ni checkout.
