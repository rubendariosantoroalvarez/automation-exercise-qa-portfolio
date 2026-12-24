# Reanudación segura de la validación UI

Estado actual: 66 casos diseñados y collectados; historial UI001 fallido V1 y bloqueado V2/V5, V6 aprobado real UI001 y V7 seis navegaciones, 7/66 acumulados con consentimiento QA temporal y cierre comprobado. No repetir UI001. El lote V7 de seis navegaciones exactas aprobó realmente 6/6, sin repetir UI001. V8 prepara cinco grupos exactos. Conservar evidencia de ambas versiones. El arranque local Windows y las pruebas de infraestructura no son aprobaciones de la aplicación.

**Diagnóstico Windows V3 (sin aprobación de UI):** perfil temporal nuevo, aviso con 211 asociados, se abrió sólo Gestionar opciones. El inventario visible de 34 controles estándar (enlaces, tooltips, botones) no mostró estados checked/aria-checked; esto no acredita ausencia de controles personalizados ni que todas las preferencias de consentimiento/interés legítimo estuvieran desactivadas. Aceptar todo y Confirmar opciones eran las acciones observadas, sin rechazo inequívoco. No se modificó ninguna opción, no se aceptó/confirmó, no se navegó más. Salida HOLD deliberada, cierre normal y cero procesos asociados al perfil. Se observaron 34 nombres DOM y 0 visibles antes y después; no es aprobación funcional. [Evidencia saneada del diagnóstico](../evidence/windows-cmp-v3/README.md).

## Gate de disponibilidad

- Utilizar copia QA independiente y perfil temporal sin cuentas/sesiones personales, navegador y controlador compatibles, headless o sesión visible según necesidad. Mantener el sandbox y el cierre normal.
- Comprobar una página local data: y ausencia de cargas residuales/recursos insuficientes. Si la causa de bloqueo sigue intacta, no repetir la misma petición.
- Reanudar live sólo si se constata un cambio legítimo en la presentación del sitio. No ocultar CMP con script, interceptar cookies, bloquear el proveedor, alterar DOM, usar textContent en lugar de texto visible ni seleccionar opciones ambiguas. V5 permite una decisión explícitamente autorizada con control visible exacto únicamente en perfil temporal QA y UI-001; [política](ui-consent-optin-v5.md). Si se presenta un rechazo inequívoco permitido, utilizar únicamente ese control normal; si no, declarar bloqueo con razón, continuar offline.
- UI-001 ya aprobó V6. Ampliar una tanda pequeña de navegación de lectura sólo con el nuevo gate exacto V7. Verificar resultados y cierre antes de una nueva tanda; no repetir casos aprobados sin cambio.
- Luego ampliar a catálogo/búsqueda, detalle, filtros y carrito temporal, respetando la política y presupuestos definidos. La disponibilidad de fixtures, productos y enlaces se verifica en la ejecución, sin rellenar valores desconocidos.
- Acciones propias de cuenta sólo con autorización expresa, registro privado nativo comprobado y lectura sana. No activar Place Order, pagar, enviar contacto/newsletter/reseña o consultar identidades ajenas. No completar la suite a costa de tráfico excesivo.
- Ante timeout, rate limit, privacidad, fuga de origen o error de cierre, detener la tanda, guardar únicamente evidencia revisada, conservar recuperación privada si corresponde y no reintentar sin cambio verificable.

Para el estado de cada ID, ver [trazabilidad](ui-traceability.csv). La clasificación de bloqueo es un resultado de infraestructura, no una prueba funcional aprobada ni un defecto de la tienda.
