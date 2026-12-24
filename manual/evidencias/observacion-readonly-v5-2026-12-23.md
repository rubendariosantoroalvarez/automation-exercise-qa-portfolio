# Observación guiada V5 — M-075

Fecha UTC: 2026-12-23. Cierre del tab: 23:32:06.617 UTC. Sesión serial de Chrome cloud con controles CUA, solamente lectura; no operador humano independiente, no Selenium ni API. Inicio no cronometrado, no se informa duración exacta. Alcance autorizado: observar superficie Contact us en tab QA propio, sin foco en campos ni envío, sin consentimiento CMP; no ejecutar M-082.

## E-V5-075 / M-075 — Pantalla Contacto sin envío

- Precondición: sesión anónima; cabecera mostraba Signup / Login, no usuario de sesión.
- Pasos de la matriz: abrir Contact us; observar campos y control de adjunto; no completar ni enviar.
- Esperado de la matriz: interfaz de contacto visible con campos para datos y mensaje; no genera ticket.
- Observación: la navegación por enlace Contact us abrió https://automationexercise.com/contact_us. AX confirmó encabezados CONTACT US y GET IN TOUCH; nota indica formulario para práctica. Tres campos de texto, área message, botón Choose File y botón Submit. La captura confirmó etiquetas Name, Email, Subject, Your Message Here, todos vacíos; Choose File indicó No file chosen. Foco AX estaba en WebArea; no se enfocó un campo ni se accionó control de formulario, no se escribió, adjuntó, envió, ni siguió enlace de feedback. No apareció CMP; no se autorizó consentimiento. Cierre explícito y normal del tab a 23:32:06.617 UTC.
- Estado: APROBADO_OBSERVADO para objetivo de inspección UI, ausencia de envío en sesión; no se verificó el backend ni la existencia/ausencia de tickets allí. No se afirma conformidad del mecanismo de envío, ni ausencia de actividad ajena.

## Consolidación

Un único nuevo caso, anteriormente NO_EJECUTADO. Tras integración en matriz manual V4: 43 aprobados observados, 2 bloqueados anteriores, 41 no ejecutados, 86 diseñados. No se intentó M-082 (requiere viewport exacto soportado). No se repitieron casos, no se promovió evidencia Selenium ni se confirmó defecto nuevo. Evidencia textual saneada de pantalla/AX, sin URL de anuncios ni datos de sesión.
