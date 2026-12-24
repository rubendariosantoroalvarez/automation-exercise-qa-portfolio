# Auditoría y propuesta de gate UI con efectos — 26 casos

**Diseño de seguridad para una fase posterior, no ejecución, no resultado, no autorización automática.** V8 se mantenía limitado a lectura. Los casos UI010–015, UI047–058 y UI059–066 contienen acciones de autenticación, cambios de carrito o gestión de una cuenta sintética. Se revisó el código versionado; no se modificaron sus fuentes ni se hicieron solicitudes para esta auditoría.

## Condiciones detectadas en la implementación

- `tests/ui/test_auth_validation.py`: UI010 genera dirección aleatoria en dominio reservado example.com, mientras UI011/UI014 usan dirección fija qa@example.com. Cambiar a identidad única reservada example.invalid en todos los campos que requieran email válido; no utilizar ni consultar una dirección real/ajena, nunca intentar adivinar una credencial. UI012/UI013/UI015 deben mantener datos deliberadamente inválidos. Las llamadas `Auth.login` y `Auth.signup_start` accionan el botón, aunque se espere validación del navegador. UI014/015 pueden llegar a segunda etapa si la validación falla; **no** activar create-account ni completar formulario, quedar en HOLD si cambia la precondición. UI010–015 actualmente tienen marcas live/ui, no una barrera stateful específica.
- `tests/ui/test_cart.py`: UI047–058 usan Detail.quantity/add, Cart.remove/refresh/proceed. Aunque no compran, crean estado de carrito y dos accionan checkout de invitado para inspeccionar el diálogo Register/Login. No hay fixture de vaciado verificado por caso; algunos tests dejan líneas. El nombre genérico live/ui no debe admitirlos a una ejecución read-only.
- `tests/ui/test_owned_account_checkout.py`: UI059–066 sí están marcados write. UI059 sólo llega a Enter Account Information, UI060–065 usan módulo owned_account con alta vía API y limpieza en finally, UI066 realiza alta/borrado por UI. Checkout.payment_entry sólo lee el enlace Place Order; no lo acciona. Conserva este veto.
- `support/accounts.py`: Account.fresh UUID+contraseña random, repr redacted. Dominio example.com está reservado, pero conviene usar example.invalid y mantener compatibilidad de recuperación histórica exacta. `_request` usa requests directos independientes, no aplica el circuito/budget de ApiClient ya probado. Migrar a un único ApiClient propio por ciclo, respetando ausencia de reintentos, códigos HTTP/negocio y 404 posterior a borrado; preservar registro si falta confirmación. No consultar a otras cuentas.
- `tests/ui/conftest.py`: fixture owned_account prepara RecoveryRecord antes del alta API; Windows ACL nativo se validó 6/6 offline y ciclo API 7/7 real, pero el consentimiento V8 y sus perfiles están restringidos a lectura. No reutilizar ese opt-in para acciones con efectos. La fixture owned_account module-scoped puede compartir estado de cuenta entre casos; separación por perfil y confirmación de estado, o identidad por caso, requieren un nuevo gate explícito.
- UI066 registra RecoveryRecord antes de signup, pero creation_attempted se activa **después** de signup_start; ante un resultado inesperado de primera etapa no asumir ausencia. Hacer seguimiento de intento, confirmación y retirada por separado desde antes de una posible mutación; comprobar login inexistente por API propia antes de retirar tras eliminación visual. No repetir DELETE si ya se intentó y el resultado es incierto. UI064 puede incluir valores propios en introspección de aserción; usar errores redacted sin datos sensibles. Nunca exportar recuperación, perfiles, cookies ni credenciales.

## Ocho grupos propuestos, exactos y separados (cada uno <=8)

Un modo explícito distinto de V8, con grupo nombrado y nodeids exactos, `--max-live-cases` igual al tamaño, `-x`, sin ejecución simultánea. El guard debe rechazar selección mixta/extra, falta de opt-in, presupuesto incorrecto y cualquier intento de combinar con grupos de lectura. Mantener `--allow-write` para cuentas propias y exigir permisos separados de acciones stateful (negativo de autenticación y carrito), no habilitar por defecto con --live. No activar en CI automáticamente. Antes de toda petición, guardas de origen HTTPS exacto, perfil temporal exclusivo, ritmo de al menos dos segundos por acción programática, una única decisión visible de consentimiento explícitamente autorizada por perfil, sin leer/editar/exportar almacenamiento. Si se usa un nuevo perfil por caso para aislar estado, exige misma autorización QA acotada; no repetir una decisión en el mismo perfil ni usar perfil personal. No contar setup/cleanup como casos extra.

### negative_login: 4 casos

- `tests/ui/test_auth_validation.py::test_ui_010_invalid_credentials`
- `tests/ui/test_auth_validation.py::test_login_client_validation[UI-011-missing-password]`
- `tests/ui/test_auth_validation.py::test_login_client_validation[UI-012-missing-email]`
- `tests/ui/test_auth_validation.py::test_login_client_validation[UI-013-malformed-email]`

### negative_signup: 2 casos

- `tests/ui/test_auth_validation.py::test_signup_client_validation[UI-014-missing-name]`
- `tests/ui/test_auth_validation.py::test_signup_client_validation[UI-015-malformed-signup-email]`

### guest_quantities: 4 casos

- `tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-047-one-minimum]`
- `tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-048-two]`
- `tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-049-four]`
- `tests/ui/test_cart.py::test_quantity_and_cart_line_total[UI-050-ten]`

### guest_item_operations: 4 casos

- `tests/ui/test_cart.py::test_ui_051_two_distinct_products`
- `tests/ui/test_cart.py::test_ui_052_repeated_add_accumulates_quantity`
- `tests/ui/test_cart.py::test_ui_053_remove_only_item`
- `tests/ui/test_cart.py::test_ui_054_remove_one_preserves_other`

### guest_persistence_invitation: 4 casos

- `tests/ui/test_cart.py::test_ui_055_cart_persists_across_refresh`
- `tests/ui/test_cart.py::test_ui_056_cart_continues_shopping`
- `tests/ui/test_cart.py::test_ui_057_guest_checkout_requires_auth`
- `tests/ui/test_cart.py::test_ui_058_guest_checkout_login_link`

### own_identity: 5 casos

- `tests/ui/test_owned_account_checkout.py::test_ui_059_registration_enter_account_information`
- `tests/ui/test_owned_account_checkout.py::test_ui_060_valid_login`
- `tests/ui/test_owned_account_checkout.py::test_ui_061_logout`
- `tests/ui/test_owned_account_checkout.py::test_ui_062_wrong_password_known_account`
- `tests/ui/test_owned_account_checkout.py::test_ui_063_duplicate_signup_own_email`

### own_checkout_review: 2 casos

- `tests/ui/test_owned_account_checkout.py::test_ui_064_checkout_address_and_order_summary`
- `tests/ui/test_owned_account_checkout.py::test_ui_065_checkout_payment_entry_visible_without_submit`

### own_register_delete: 1 casos

- `tests/ui/test_owned_account_checkout.py::test_ui_066_register_and_delete_synthetic_user`


## Gates de efectos y limpieza

**Negativo de autenticación:** cada caso comienza anónimo, sin cuenta existente ni credencial personal, inspeccionar campos mediante DOM real; usar exclusivamente identidad sintética aleatoria reservada, nunca completar ni enviar create-account. Si se permite una sesión compartida sólo para negativas, debe observar anonimato antes y después de cada caso; cualquier login inesperado, segunda etapa no prevista o sospecha de creación abre circuito y retiene evidencia. En caso de posible persistencia de una identidad propia (no en UI010 login), conservar mecanismo de recuperación verificado y no adivinar credenciales. Preferir perfil separado por caso mientras no se demuestre limpieza/aislamiento.

**Carrito invitado:** perfil temporal anónimo independiente por caso. Consentimiento sólo normal y autorizado en ese perfil. Validar carrito inicial vacío con Cart.open y #empty_cart visible/zero items; no borrar líneas desconocidas. Registrar IDs de productos que el caso está autorizado a agregar antes de ejecutar add (ej. 1 o 1/2 según fuente), no registrar cookies ni valores de sesión. En finally, si origen/perfil/circuito siguen sanos, abrir carrito por vía normal, verificar que todas las líneas pertenecen a los IDs del caso, eliminar sólo esas líneas mediante Cart.remove, comprobar items vacío y texto Cart is empty, comprobar que el perfil sigue anónimo. Si no puede comprobarse estado o limpieza, retener bloqueo y recuperar únicamente por flujo privado autorizado; no poner otra prueba encima ni borrar perfil/registro para ocultar efecto pendiente. UI057/058 sólo accionan Proceed to Checkout de invitado y leen diálogo/link de login; es condición detenerse ante cualquier destino de orden/pago u autenticación inesperado. Nunca activar Place Order.

**Cuenta propia:** un perfil exclusivo por caso y una identidad propia aleatoria, o una cuenta de grupo sólo si se acredita estado de autenticación/carrito después de cada caso. Antes de primer alta/acción potencial de cuenta, comprobar guarda nativa actual y preparar registro RecoveryRecord (Windows exige AE_WINDOWS_RECOVERY_OPT_IN=1 en proceso de QA y nunca por defecto); mantener hasta comprobar ausencia. Uso del mismo ApiClient con circuito y presupuesto, sin red después de fallo de disponibilidad o pérdida de propiedad/consentimiento, y nunca intentar otras cuentas. Crear sólo fixture única; comprobar el usuario propio por observación y/o detalle autorizado; no borrar cuenta no confirmada. Antes de checkout verificar carrito propio y sumar sólo fixture; no Place Order, pago ni envío exterior. Limpiar carrito propio por UI cuando sea verificable, logout si procede, borrar cuenta propia por ruta autorizada y verificar negocio404/HTTP permitido mediante login propio posterior; entonces retirar registro privado. Si el borrado se intentó y queda incierto, detener, preservar registro y usar procedimiento de recuperación sólo tras disponibilidad sana y permiso. No intentar automáticamente otro ciclo. No cerrar/liberar recuperación antes de verificación; cerrar normalmente el navegador y no forzar procesos. UI066 debe demostrar borrado en interfaz y login fallido + readback API404 propio; no confundir pantalla con persistencia verificada. UI059 detiene previo a create-account y comprueba ausencia si existe efecto incierto de la primera etapa. UI065 sólo observa enlace.

**Estado:** no se ejecutó ninguna de estas pruebas con efectos durante esta auditoría. El ciclo API de cuenta propia anterior no acredita UI ni autoriza acciones nuevas automáticamente. Completar V8 de lectura primero; después diseñar y comprobar los nuevos gates con dobles/fuentes exactas y decidir la ejecución separada, sin pagos, datos reales, cuentas ajenas ni reintentos repetitivos.

## Continuidad entre copias QA

El veto local del registro privado impide una nueva alta si `reports/private-recovery` contiene una recuperación pendiente. También debe existir un control operativo independiente antes de *cada* lote, aunque cambie la copia de fuentes: verificar que todos los perfiles QA anteriores estén retirados y que no exista cuenta/carrito/operación propia pendiente de confirmar. Un directorio nuevo no convierte un efecto remoto incierto en retirado. Si la evidencia anterior no permite confirmar el cierre, **suspender todos los carriles stateful** hasta resolverlo de manera controlada, sin reintentos automáticos ni leer/exportar credenciales, cookies o perfiles. El historial de cada copia y la ruta privada de recuperación se mantienen fuera del ZIP/repositorio. No confundir la verificación local de ACL con comprobación del retiro remoto.
