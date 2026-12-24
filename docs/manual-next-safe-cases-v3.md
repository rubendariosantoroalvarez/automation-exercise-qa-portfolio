# Plan de ejecución manual restante: alcance seguro

Fecha de clasificación: 2026-12-23 UTC. Fuente: `manual/casos.csv` consolidado (86 casos: 29 APROBADO_OBSERVADO, 2 BLOQUEADO, 55 NO_EJECUTADO). Este documento es planificación, no ejecución, no cambia resultados ni es una autorización de tráfico. Las observaciones anteriores fueron mediante navegador guiado, no un operador humano independiente.

## Clasificación exclusiva de los 55 pendientes

| Clase | Cantidad | Condición |
|---|---:|---|
| A | 15 | Lectura, navegación o búsqueda mediante UI ordinaria; no datos ni efectos persistentes. Algunas requieren capacidad de la herramienta o precondición. |
| B | 35 | Formularios de autenticación/alta, carrito sintético propio o revisión de pedido sin finalizar. Requieren ámbito aprobado, fixture aislada controlada y limpieza verificable; no están autorizados por esta clasificación. |
| C | 0 | Comprar, enviar contacto o suscripción, usar cuentas ajenas u otros efectos no seguros: excluidos. Ningún pendiente exige tales acciones para cumplir sus pasos escritos. |
| D | 5 | Oráculo funcional insuficiente: explorar sin declarar conformidad hasta aclarar la regla. Los que impliquen carrito heredan las restricciones B. |
| **Total** | **55** | Sin duplicar IDs. |

### A — siguientes candidatos de lectura

Ejecutar únicamente tras confirmación de disponibilidad y coordinación de una única ventana serial, con navegador limpio anónimo; esperar observación estable entre acciones. El caso M-044 continúa condicionado: no usar el enlace Tops que bloqueó M-043. No repetir casos aprobados para generar otra evidencia; una navegación de preparación no equivale a una nueva prueba.

| ID | Dependencia y procedimiento seguro | Criterio observable para aprobar |
|---|---|---|
| M-006 | Home → Products → ficha A; Atrás → Adelante mediante controles reales del navegador. | Volver al catálogo y recuperar exactamente A. Si la herramienta no ofrece historial, pendiente. |
| M-009 | Abrir Signup/Login sin introducir ni enviar nada. | Bloques de login y alta distinguibles; nombre, email y acción nueva visibles. |
| M-030 | Desde Home abrir ficha de un producto destacado elegido y anotar nombre. | Nombre de ficha coincide con el seleccionado. |
| M-033 | Desde una ficha abrir Products mediante cabecera. | Título catálogo, tarjetas y búsqueda disponibles. |
| M-037 | En catálogo, búsqueda vacía; un envío de consulta de catálogo. | Lista general o validación explícita, sin error fatal. No inferir cuál política se exige. |
| M-038 | En catálogo, una letra común; una consulta. | Resultados o validación explícita; no certificar longitud mínima no documentada. |
| M-044 | Expandir Women, entrar por una opción visible alternativa a Tops; si el filtro Women se confirma, expandir Men y elegir opción visible. | Encabezado y destino Men correspondiente al filtro elegido, no Women. Sin ruta inventada ni repetir M-043; si la precondición no se consigue sin bloqueo, pendiente. |
| M-074 | Abrir carrito anónimo vacío sólo para lectura. | No permite revisión sin líneas y se ofrece continuar comprando; no forzar checkout. |
| M-075 | Abrir Contact us sólo si se autoriza esa página; no llenar, adjuntar ni enviar. | Campos de datos, mensaje y adjunto visibles; no presentar ticket. |
| M-078 | Pie del carrito anónimo vacío; no escribir ni pulsar suscripción. | Campo y acción de suscripción visibles. |
| M-079 | Home y foco inicial; Tab únicamente hasta navegación; activar Products por teclado si la herramienta y foco visible lo permiten. | Controles alcanzables y navegación correcta; no equivale a auditoría WCAG. |
| M-080 | En catálogo, enfocar búsqueda mediante Tab o clic; inspeccionar foco y accionamiento sin enviar. | Entrada operable e identificación del control de búsqueda. Documentar nombre accesible observado, sin afirmar uno no visto. |
| M-082 | Sólo si hay interfaz de viewport documentada; tamaño exacto 390×844, catálogo. | Menú, búsqueda y primer producto utilizables sin solapamiento impeditivo. No improvisar emulación. |
| M-083 | Home, desplazamiento al fondo y regreso manual (sin flecha). | Cabecera y zona inicial recuperadas. |
| M-084 | Catálogo cargado; una recarga ordinaria, sin reenvío de formulario. | Título, búsqueda y tarjetas válidos después de recargar. |

Orden práctico de un lote inicial: M-030, M-006, M-033, M-080, M-037, M-038, M-084; después M-044 si precondición válida; M-009; M-074/M-078; M-075 sólo con permiso de lectura; M-079/M-083/M-082 si las capacidades están disponibles. El bloqueo Windows CMP no se resuelve con este plan; no cambiar de navegador/origen para eludirlo. El navegador cloud es un entorno con su propia evidencia y no prueba Selenium en Windows.

### B — sesión propia sintética y limpieza

Las 35 pruebas se mantienen pendientes. Sólo bajo autorización explícita de este nuevo alcance en UI, verificar entorno público de práctica, ausencia de sesión ajena, identidad propia aleatoria, no emails reales, no datos personales reales, credenciales temporales de fixture no incluidas en evidencia, y mecanismo de eliminación propia **ya verificado en esa misma interfaz** o un plan aprobado de recuperación. Si la limpieza no está disponible, no crear estados persistentes. La limpieza API anterior, si existe, no demuestra recuperación de checkpoints de UI. Nunca borrar una identidad no asociada inequívocamente a la fixture creada. No automatizar reintentos ante autenticación fallida. Antes de empezar, confirmar el alcance de carrito/revisión sin compra; observar sólo etapa de revisión y nunca `Place Order`, pago, descarga de factura real ni envío exterior.

| ID | Dependencia/acción planificada | Resultado esperado a verificar |
|---|---|---|
| M-010 | Alta propia única y borrado propio inmediatamente tras completar el caso. | Creación, identificación y eliminación confirmadas. |
| M-011 | Cuenta propia existente durante sesión cerrada; un intento de duplicado. | Rechazo explícito, sin segunda cuenta. |
| M-012 | Formulario registro; correo sintético sin arroba; un intento. | Validación, sin avance o alta. |
| M-013 | Formulario registro; email vacío, nombre sintético. | Validación requerida; sin alta. |
| M-014 | Registro con nombre vacío y correo sintético único. | No avanza ni crea cuenta. |
| M-015 | Primera etapa con nombre/email propios sintéticos; abandonar segunda sin crear. | Primera etapa se conserva en campos visibles. |
| M-016 | Segunda etapa propia, datos ficticios, contraseña vacía; un intento. | Validación, sin alta. |
| M-017 | Segunda etapa propia, dirección ausente; un intento. | Validación de domicilio, sin alta. |
| M-018 | Fixture propia existente, sesión cerrada; login correcto. | Identificación de la fixture. |
| M-019 | Misma cuenta propia cerrada, contraseña distinta sintética; un intento. | Error y no sesión. |
| M-020 | Correo aleatorio no asociado a persona, sesión anónima; una prueba negativa. | Error genérico y no sesión. |
| M-021 | Login propio con contraseña vacía. | Validación y no sesión. |
| M-022 | Fixture propia autenticada. | Logout y cabecera anónima. |
| M-023 | Fixture propia inequívoca y eliminación autorizada; comprobar rechazo de login una vez. | Eliminación confirmada y credenciales rechazadas. |
| M-050 | Carrito sintético vacío, A con precio anotado. | A, cantidad 1 y precio exacto. |
| M-051 | Carrito propio vacío; agregar A/B distintos. | Dos líneas con subtotales consistentes. |
| M-052 | Ficha A, cantidad 4; carrito propio vacío. | Cuatro unidades y subtotal 4×precio. |
| M-053 | Cantidad 1 de A; carrito propio vacío. | Exactamente una unidad. |
| M-057 | Agregar A dos veces consecutivas en carrito propio vacío. | Total dos unidades; documentar representación de filas. |
| M-058 | Dos líneas propias A/B. | Eliminar sólo B, conservar A. |
| M-059 | Carrito propio con A únicamente. | Eliminar A, estado vacío confirmado. |
| M-060 | Agregar A, modal Continue shopping, volver al carrito. | Navegación continúa y A permanece. |
| M-061 | Una recomendación A identificada, agregar sólo a carrito propio. | ID correcto. |
| M-062 | Carrito propio con A, navegar ida y vuelta. | Línea y cantidad se conservan. |
| M-063 | Cuenta propia preexistente, anónimo con A, login propio. | Persistencia de A tras autenticación. |
| M-064 | Anónimo con carrito propio no vacío; abrir checkout sin orden. | Solicita registro/login. |
| M-065 | Desde diálogo anterior, cancelar. | Carrito con A intacto. |
| M-066 | Fixture propia autenticada y carrito A. | Revisión y direcciones, sin orden. |
| M-067 | Fixture propia con dirección ficticia conocida; revisión. | Componentes de entrega coinciden. |
| M-068 | Misma condición, datos de facturación. | Componentes de facturación coinciden. |
| M-069 | Carrito A×2 y B×1 propio, precio conocido; revisión. | Suma 2×pA+pB correcta. |
| M-070 | Revisión propia; comentario ficticio breve sólo en campo. | Valor visible antes de enviar; ningún pedido. |
| M-071 | Nueva fixture única, alta–carrito–revisión; eliminar propia. | Revisión disponible y limpieza confirmada, cero orden. |
| M-072 | Fixture propia cerrada, login–carrito–revisión. | B conservado; detener antes de orden y cerrar sesión. |
| M-073 | Anónimo con A, registro de fixture distinta desde invitación de checkout. | Persistencia de A, revisión sin ordenar y limpieza propia. |

Separar lotes: (1) validaciones de formulario M-012–017, M-020–021; únicamente cuando la ausencia esperada de persistencia y recuperación estén cubiertas; (2) ciclo de identidad M-010 como prueba aislada y con su borrado; otra fixture controlada para M-011,018,019,022,023; (3) carrito propio M-050–053,057–062, limpiando líneas y cierre tras cada precondición que exija vacío; (4) invitación anónima M-064–065; (5) revisión M-063,066–073 sólo con permiso, prerequisitos y cleanup. M-070 limita su escritura al campo y no autoriza envío. No contar preparaciones compartidas como pruebas adicionales. Si una suite deja cuenta o carrito pendiente, detener y consignar mantenimiento necesario; no iniciar otra fixture por sustitución silenciosa.

### C — excluidos, sin IDs pendientes

Los 55 casos no incluyen una compra o una presentación efectiva de Contacto/Suscripción. M-075 y M-078 son inspecciones; M-066–073 se limitan a revisión previa al envío. No completar ni enviar contacto/suscripción, no usar mecanismos de pago, no activar pedidos, no probar credenciales ajenas, no consumir servicios pagados. Esto es un veto transversal, no un incremento del total de pruebas ni un resultado marcado como aprobado.

### D — oráculo pendiente

| ID | Regla por aclarar | Exploración admisible sólo bajo alcance correspondiente |
|---|---|---|
| M-039 | ¿Se recortan espacios externos? | Comparar conjuntos visible y conocido sin inferir equivalencia obligatoria (A). |
| M-040 | ¿La búsqueda es insensible a mayúsculas? | Comparar después de documentar término exacto de referencia, no asegurar igualdad sin política (A). |
| M-054 | ¿Cantidad cero se rechaza o normaliza? | Sólo UI y carrito propio con limpieza verificada (B); no declarar PASA por intuición. |
| M-055 | ¿Cantidad negativa se rechaza o normaliza? | Igual B, sin manipular DOM ni endpoints. |
| M-056 | ¿Decimal se rechaza, redondea o trunca? | Inspeccionar validación de campo en UI propia; no certificar regla sin documentación (B si hay efectos). |

Para estos cinco el próximo resultado podrá ser una observación descriptiva, no un veredicto de conformidad, hasta acordar oráculo inequívoco. D es una clasificación de planificación, no un estado añadido a la matriz.

## Criterios de parada y control

M-043 bloqueado por localización, M-032 bloqueado por condición incompleta del carrusel: no repetir ninguno sin corrección o evidencia de precondición verificable. Los 29 aprobados tampoco se repiten para inflar cobertura. Suspender ante CMP sin rechazo inequívoco, timeout real, 429/5xx, sesión no propia, efecto no esperado, incertidumbre de limpieza o conflicto con otra prueba. No evadir bloqueos ni ads/consentimiento, ni manipular DOM/backend. Registrar exacto ID, fecha, entorno, esperado/observado, evidencia saneada y estado; en caso de precondición ausente distinguir BLOQUEADO de NO_EJECUTADO según se haya intentado o no. Ningún caso cambia de estado por este documento.
