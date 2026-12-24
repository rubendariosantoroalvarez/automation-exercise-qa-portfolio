# Observación guiada V4 · UI pública, sólo lectura

Fecha: 2026-12-23 UTC. Cierre explícito del tab a 22:44:39.010 UTC (reloj de la sesión). No se fijó reloj al inicio, por lo que no se informa duración exacta. Entorno: navegador Chrome cloud guiado con controles CUA, navegación serial; no ejecución humana independiente, no Selenium local ni API. Sitio público destinado a práctica: https://automationexercise.com/.

Alcance: los pendientes clase A del plan. 13 aprobados observados, 0 bloqueados nuevos, 2 de clase A no iniciados. No navegación a Contact us (M-075, permiso sólo lectura de esa página no inequívoco); M-082 no iniciado porque no se encontró interfaz documentada de viewport móvil exacto 390×844. No se cambiaron tamaño o configuración del navegador, no se eludieron restricciones. 2 interstitials publicitarios cerrados con control Close explícito; no se otorgó consentimiento. No se creó cuenta, no se ingresaron credenciales, no se alteró carrito, no hubo checkout, contacto, formulario de suscripción ni pago. Las navegaciones a páginas existentes fueron precondiciones, no casos adicionales. No se repitieron M-043 ni M-032. No se afirma defecto nuevo.

## Evidencia textual saneada

### E-V4-006 / M-006 — Atrás y adelante del navegador
- Esperado: Revierte al catálogo y recupera la ficha A sin otra selección ni cambio de identidad.
- Observado: Home → Products → Stylish Dress /product_details/4. Atrás al /products con ALL PRODUCTS y búsqueda; Adelante restauró /product_details/4. Captura visual confirma Stylish Dress y Rs. 1500.
- Estado: APROBADO_OBSERVADO.

### E-V4-009 / M-009 — Formulario inicial de registro
- Esperado: Campos de registro y acción diferenciados del inicio de sesión.
- Observado: Signup / Login, /login. Captura muestra Login to your account con Email Address/Password/Login; New User Signup! con Name/Email Address/Signup. No se ingresaron datos ni accionaron botones.
- Estado: APROBADO_OBSERVADO.

### E-V4-030 / M-030 — Tránsito de producto destacado a ficha
- Esperado: Se llega a ficha de ese nombre.
- Observado: Portada FEATURES ITEMS: Sleeveless Dress, enlace ficha /product_details/3. Tras cerrar anuncio con Close visible, ficha /product_details/3; heading Sleeveless Dress (Women > Dress).
- Estado: APROBADO_OBSERVADO.

### E-V4-033 / M-033 — Regreso ficha conserva accesibilidad de catálogo
- Esperado: Catálogo vuelve a mostrar conjunto disponible y búsqueda.
- Observado: Desde ficha Sleeveless Dress, enlace Products de cabecera llevó a /products, ALL PRODUCTS, campo search_product y tarjetas Blue Top y Men Tshirt.
- Estado: APROBADO_OBSERVADO.

### E-V4-037 / M-037 — Búsqueda vacía
- Esperado: Comportamiento explícito (lista general o validación), sin error fatal; especificación a confirmar.
- Observado: Entrada vacía observada en /products; una pulsación de lupa llevó a /products?search=, ALL PRODUCTS, campo vacío y tarjetas Blue Top y Men Tshirt. No error fatal visible.
- Estado: APROBADO_OBSERVADO.

### E-V4-038 / M-038 — Búsqueda de un carácter
- Esperado: Interfaz responde sin caída y devuelve resultados o validación explícita; mínimo no definido.
- Observado: Consulta s (una letra), una pulsación de lupa; /products?search=s, entrada s y heading SEARCHED PRODUCTS con tarjetas Blue Top, Men Tshirt y Sleeveless Dress. No determina longitud mínima ni precisión.
- Estado: APROBADO_OBSERVADO.

### E-V4-044 / M-044 — Cambio de categoría Women a Men
- Esperado: Destino y encabezado corresponden al filtro Men, no al anterior.
- Observado: Desde ficha, expandió Women y eligió DRESS (no Tops); /category_products/1, WOMEN - DRESS PRODUCTS. Expandió Men, eligió JEANS; /category_products/6, MEN - JEANS PRODUCTS y Soft Stretch Jeans.
- Estado: APROBADO_OBSERVADO.

### E-V4-074 / M-074 — Checkout de carrito vacío
- Esperado: No se permite revisar pedido sin líneas; se ofrece continuar comprando.
- Observado: Cart anónimo /view_cart: Cart is empty! Click here to buy products, enlace al catálogo, ningún control de checkout visible en captura ni árbol. No se intentó forzar revisión.
- Estado: APROBADO_OBSERVADO.

### E-V4-078 / M-078 — Suscripción en pie de carrito sin envío
- Esperado: Componente presente también en carrito.
- Observado: En el mismo carrito, sección SUBSCRIPTION con Your email address vacío y botón naranja de flecha (AX ID subscribe). Sin entrada de datos ni acción.
- Estado: APROBADO_OBSERVADO.

### E-V4-079 / M-079 — Navegación por teclado en menú
- Esperado: Controles alcanzables por teclado y navegación coherente; no certificación WCAG.
- Observado: En Home, secuencia Tab enfocó logo, Home y Products, respectivamente; captura con Products destacado. Return inició navegación; anuncio con Close explícito cerrado, /products y ALL PRODUCTS confirmados.
- Estado: APROBADO_OBSERVADO.

### E-V4-080 / M-080 — Foco en entrada de búsqueda
- Esperado: Campo operable; documentar nombre accesible e indicación visual si existe.
- Observado: Clic en búsqueda /products: AX señaló foco search_product. Escritura s visible en entrada enfocada; botón con icono lupa e ID submit_search. No certificación de nombre accesible de la lupa.
- Estado: APROBADO_OBSERVADO.

### E-V4-083 / M-083 — Desplazamiento manual hacia arriba
- Esperado: Es posible recuperar cabecera y zona inicial.
- Observado: Home, tecla End: captura visible con SUBSCRIPTION y copyright al fondo; tecla Home: captura visible de logo, navegación, banner, CATEGORY y FEATURES ITEMS. No se usó flecha.
- Estado: APROBADO_OBSERVADO.

### E-V4-084 / M-084 — Recarga de catálogo sin pérdida de controles
- Esperado: Se conserva una pantalla válida y navegable, sin depender de estado anterior.
- Observado: Recarga ordinaria de /products: antes y después, mismo destino, ALL PRODUCTS, búsqueda y tarjetas Blue Top y Men Tshirt; navegación Home disponible.
- Estado: APROBADO_OBSERVADO.

## Resultado y límites

- 13 IDs únicos, previamente NO_EJECUTADO: M-006, M-009, M-030, M-033, M-037, M-038, M-044, M-074, M-078, M-079, M-080, M-083, M-084.
- Después de integrar este delta: 42 aprobados observados, 2 bloqueados anteriores, 42 pendientes sobre 86.
- Registros en este delta son extractos textuales de pantalla / accesibilidad observados; no se guardan URLs de anuncios, cookies, tokens, identificadores de sesión ni capturas completas.
- M-044 completa una transición Women Dress → Men Jeans; no demuestra la corrección del intento anterior de Tops (M-043), que continúa bloqueado.
- M-074 sólo inspecciona el carrito vacío, no demuestra bloqueo de una ruta de checkout forzada; la prueba escrita exige no forzarla.
- M-079, M-080 no certifican accesibilidad WCAG completa.
- Cierre comprobado del tab a las 22:44:39.010 UTC. Sin acciones posteriores sobre el sitio.
