# Auditoría de las próximas tandas UI — planificación, no ejecución

Fuente: los tests y Page Objects versionados. UI-001 V6 aprobado real; V7 excluye ese caso y limita el lote a seis navegaciones. **Esta auditoría no cambia estados ni autoriza automáticamente nuevos intentos.** Las tandas candidatas se seleccionarán por nombre, con allowlist exacta; no se admiten expresiones arbitrarias ni escritura. Antes de habilitar una tanda, revisar resultado de la anterior, corregir bloqueos materiales y determinar si corresponde nueva autorización.

## 33 casos de lectura restantes después del lote de navegación V7

- UI-007: test_navigation_from_home abre Home, navega al enlace /contact_us, comprueba destino y heading GET IN TOUCH; no llama a fill, submit de formulario, upload ni mensaje.
- UI-009: Auth.open abre /login y lee encabezados login/signup y atributo type del campo contraseña. No invoca Auth.login ni signup_start.
- UI-016–021: Catalog.open/listings/detail y Detail.details; lectura de tarjetas, rutas, campos y navegación a detalle, sin cantidad ni carrito. UI-022 lee value/type de cantidad por defecto, no la modifica. UI-023 lee visibilidad de campos de reseña, no los rellena o envía.
- UI-024–031: Catalog.search rellena exclusivamente campo de búsqueda de producto y envía consulta, no datos de cuenta/contacto, sólo resultados de catálogo. UI-030 supone coincidencia sin distinguir mayúsculas; si falla, conservar hipótesis exploratoria, no atribuir defecto sin criterio. UI-031 usa token no personal, no credencial.
- UI-032–038: expansión de categoría y enlace normal, heading y lista; M-043 Tops bloqueado en recorrido anterior no se considera resuelto por diseño. UI-039–046: filtro marca y detalle primer producto, comparación del atributo Brand.
- Page Objects de estos caminos no usan Account, Detail.add/quantity, Cart.proceed, Checkout.payment_entry, Auth.login/signup_start, ni campos de contacto/reseña/suscripción para enviar. Navegación permitida únicamente dentro origen de práctica. No autoriza futuras modificaciones de esos métodos.

Cada tanda debería usar perfil temporal QA recién creado y guardado, sólo una decisión visible previamente autorizada si aparece el exacto CMP; se mantiene sesión interna de navegación read-only únicamente durante la tanda, sin lectura/edición/exportación de cookies o storage. Cuando el primer caso navega directamente a catálogo/detalle, debe abrir por mecanismo normal la portada como preparación de consentimiento, sólo después de verificar perfil local en blanco, sin aserciones UI001 ni sumar esa preparación como ejecución de caso. Salir ante privacidad ambigua, repetición de prompt, destino ajeno, disponibilidad, error o limpieza incompleta. Sin reintentos, `-x`, acciones programáticas espaciadas al menos dos segundos, máximo ocho por tanda. No habilitar en CI.

### surface_catalog: 8 casos

- `tests/ui/test_navigation.py::test_navigation_from_home[UI-007-contact-form-read-only]`
- `tests/ui/test_auth_validation.py::test_ui_009_login_and_signup_forms`
- `tests/ui/test_catalog.py::test_ui_016_catalog_contains_valid_cards`
- `tests/ui/test_catalog.py::test_ui_017_product_links_are_unique`
- `tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-018-first-product]`
- `tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-019-second-product]`
- `tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-020-third-product]`
- `tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-021-fourth-product]`

### detail_surface: 2 casos

- `tests/ui/test_catalog.py::test_ui_022_default_quantity`
- `tests/ui/test_catalog.py::test_ui_023_review_form_surface`

### search_queries: 8 casos

- `tests/ui/test_search_filters.py::test_search_known_product[UI-024-blue-top]`
- `tests/ui/test_search_filters.py::test_search_known_product[UI-025-men-tshirt]`
- `tests/ui/test_search_filters.py::test_search_known_product[UI-026-sleeveless-dress]`
- `tests/ui/test_search_filters.py::test_search_known_product[UI-027-winter-top]`
- `tests/ui/test_search_filters.py::test_search_known_product[UI-028-summer-white-top]`
- `tests/ui/test_search_filters.py::test_search_known_product[UI-029-fancy-green-top]`
- `tests/ui/test_search_filters.py::test_search_known_product[UI-030-case-insensitive]`
- `tests/ui/test_search_filters.py::test_ui_031_search_nonexistent`

### categories: 7 casos

- `tests/ui/test_search_filters.py::test_categories[UI-032-women-dress]`
- `tests/ui/test_search_filters.py::test_categories[UI-033-women-tops]`
- `tests/ui/test_search_filters.py::test_categories[UI-034-women-saree]`
- `tests/ui/test_search_filters.py::test_categories[UI-035-men-tshirts]`
- `tests/ui/test_search_filters.py::test_categories[UI-036-men-jeans]`
- `tests/ui/test_search_filters.py::test_categories[UI-037-kids-dress]`
- `tests/ui/test_search_filters.py::test_categories[UI-038-kids-tops]`

### brands: 8 casos

- `tests/ui/test_search_filters.py::test_brands[UI-039-polo]`
- `tests/ui/test_search_filters.py::test_brands[UI-040-hm]`
- `tests/ui/test_search_filters.py::test_brands[UI-041-madame]`
- `tests/ui/test_search_filters.py::test_brands[UI-042-mast-harbour]`
- `tests/ui/test_search_filters.py::test_brands[UI-043-babyhug]`
- `tests/ui/test_search_filters.py::test_brands[UI-044-allen-solly-junior]`
- `tests/ui/test_search_filters.py::test_brands[UI-045-kookie-kids]`
- `tests/ui/test_search_filters.py::test_brands[UI-046-biba]`


## 26 casos restantes que no son lectura simple

- UI-010–015: envío de formularios negativos de login/registro. Aunque se espera validación o rechazo, existe interacción de autenticación; algunos datos actuales emplean ejemplo fijo. Requiere revisión de datos sintéticos, identificadores únicos de dominio reservado y una política específica de no crear cuentas/limpieza en caso de comportamiento inesperado. No tratar como lectura ni habilitar con el gate anterior.
- UI-047–058: cambian carrito de invitado y prueban paso a revisión/invitación. No realizan compra, pero requieren perfil independiente por prueba y verificación de vaciado/retorno de efectos del carrito, consentimiento propio explícito si corresponde, sin persistir carrito de un caso al siguiente. No habilitar mediante lote read-only. Si efecto de `proceed` no coincide con expectativa, detener antes de cualquier envío.
- UI-059–066: marcados `write`, alta parcial, cuenta propia, login/logout, duplicado, carrito, revisión, borrado. Se requiere registro privado previamente comprobado, vinculación de propiedad y control de efectos UI/API, autorización separada y cierre/limpieza comprobados. La prueba API propia 7/7 no demuestra ciclo de interfaz completo. UI-065 sólo comprueba disponibilidad de Place Order, nunca lo acciona. Ningún pago, compra, entrega de datos reales o envío contacto/reseña/suscripción.

Los 26 casos están fuera del lote de lectura. Esta planificación no se contabiliza como aprobada. Antes de ampliar, debe comprobarse que cada ID sigue sin ejecutar y que su fuente coincide con la revisada.
