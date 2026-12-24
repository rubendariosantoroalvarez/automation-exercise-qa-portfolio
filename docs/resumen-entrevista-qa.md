# Resumen profesional para entrevista QA Manual / Automation

Proyecto formativo de práctica Automation Exercise

**Cómo presentarlo con honestidad:** es un portfolio personal/formativo desarrollado con asistencia de IA, no una experiencia laboral en Automation Exercise ni un sistema de la empresa intervenido por vos. Las ejecuciones automatizadas tienen registros técnicos; no digas que hiciste manualmente 86 casos ni que escribiste todo sin asistencia. Revisá y practicá explicar los ejemplos antes de una entrevista. Los números definitivos se toman del informe consolidado, no de un borrador ni de una suite recolectada.

## Presentación oral (45–60 segundos)

«Estoy construyendo un portfolio de QA manual y automatización sobre un sitio público de práctica de e-commerce. El proyecto organiza requisitos, casos de prueba y criterios esperados en matrices de trazabilidad. Integra Python, Selenium WebDriver y Pytest con Page Object Model; Requests y Postman para contratos API, y SQLite para comprobar reglas de integridad en una base sintética independiente. Utilicé asistencia de IA para desarrollar y revisar las pruebas y generar evidencias. Lo más importante que estoy aprendiendo es distinguir un fallo funcional, un error del script, una hipótesis de datos y un bloqueo del entorno, y conservar los resultados anteriores cuando corrijo una prueba. No busco forzar todos los casos a pasar: quiero que sean reproducibles y que los resultados estén respaldados.»

Si no revisaste personalmente una parte, decí «el portfolio incluye» o «la ejecución registró» en vez de adjudicarte esa ejecución. No presentes el proyecto como empleo ni afirmes experiencia profesional no acreditada.

## Qué podés explicar mostrando el portfolio

| Área | Herramientas y conocimiento que demuestra |
|---|---|
| Diseño manual | Casos positivos/negativos, valores límite, particiones, precondiciones, resultado esperado/observado, prioridad de riesgo, casos bloqueados y no ejecutados. Observación guiada no equivale a ejecución humana independiente. |
| Automatización UI | Python, Selenium WebDriver, Pytest, Page Object Model, fixtures, selectores explícitos, esperas, aserciones y JUnit. Separación de navegación, datos y lógica de prueba. |
| API | Requests, métodos HTTP, respuesta JSON, status HTTP vs responseCode de negocio, datos sintéticos, verificación de identidad/propiedad, circuito de disponibilidad y retiro. Postman exportado y scripts verificados sintácticamente; no afirmar ejecución runtime de Postman. |
| SQL | SQLite, claves únicas, integridad referencial, valores inválidos, rollback y consultas; base sintética independiente, nunca base de datos del servicio de práctica. |
| Evidencia / defectos | Informe, matriz por ID, JUnit y consola saneada, defectos estilo Jira con reproducibilidad, causa confirmada o hipótesis, severidad/impacto y criterio de cierre. |
| Git / CI | Versiones y commits reales, pruebas locales y workflow GitHub Actions definido; no afirmar CI hospedado ejecutado ni repo publicado antes de autorización/revisión. |

## Tres situaciones para responder con STAR

**1. Una prueba falló por el oráculo, no necesariamente por el producto (API).**  
Situación: en la ejecución V1 dos búsquedas no cumplían una regla literal del nombre de producto. Tarea: comprobar qué exigía el contrato publicado. Acción de la solución asistida: separar contrato documentado (respuesta estructurada y productos devueltos) de observación léxica exploratoria; versionar el criterio sin borrar los fallos anteriores y repetir sólo los tres casos afectados. Resultado real: V2 aprobó esos tres contratos; V1 quedó intacto. Aprendizaje: no cambiar esperado sólo para conseguir verde, justificar con requisito/evidencia.

**2. Bloqueo del entorno y cierre controlado (Selenium).**  
Situación: el consentimiento de privacidad impedía ver nombres; también hubo un bloqueo inicial de navegador local. Tarea: separar visibilidad de disponibilidad y respetar el consentimiento. Acción: detectar explícitamente el aviso, marcar bloqueado sin forzar; después la autorización se limitó a un perfil QA temporal, con verificación de origen/perfil y arranque local, sin la cuenta personal. Resultado real: UI001 y sucesivos escenarios read-only fueron ejecutados con evidencia, conservando bloqueo y fallo históricos. Aprendizaje: un skip no es un pass y no equivale a defecto del sitio.

**3. Recuperar un efecto pendiente y preservar el resultado (carrito).**  
Situación: UI051 quedó bloqueado al no poder verificar el control de cierre del modal después de añadir un producto. Tarea: no dejar operaciones o perfiles pendientes. Acción: detener todos los carriles stateful, conservar el perfil exacto, revisar metadatos/propiedad y recuperar sólo la fila propia ID1 qty1 mediante retiro nativo normal; verificar vacío y anonimato, cierre normal y ningún proceso relacionado. Después, una inspección estática reveló un botón nativo de tipo submit por defecto, sin formulario asociado; se corrigió exclusivamente la condición de seguridad y se probó de nuevo el control con la misma operación original. Resultado: recuperación confirmada y funcionamiento del cierre nativo, pero el retest de UI051 registró una discrepancia de la tupla del segundo producto y siguió FAIL. La investigación posterior tiene evidencia separada; no atribuir causa sin el diagnóstico del informe final. Aprendizaje: resolver un bloqueo de infraestructura no convierte un fallo funcional en éxito.

## Preguntas típicas y respuestas breves

- **¿Qué es Page Object Model?** Es una forma de agrupar selectores y acciones de cada página en objetos reutilizables; el caso define el flujo y las aserciones, sin duplicar interacción.
- **¿Qué diferencia hay entre un caso fallado y bloqueado?** Fallado: se pudo evaluar la aserción y el observado no coincidió. Bloqueado: faltó una condición para evaluarla con fiabilidad o apareció una situación insegura.
- **¿Por qué esperas explícitas?** Para aguardar una condición observable (visibilidad, ruta o estado), no asumir que por transcurrir un tiempo fijo el control está listo.
- **¿Qué harías si una búsqueda devuelve nombres diferentes?** Compararía requisito con observado, comprobaría asociación entre tarjeta y detalle, registraría texto exacto y ruta; no cambiaría la regla sólo para aprobar. Si se corrige un criterio con justificación, conservaría ambos resultados.
- **¿Qué verificás en una API?** HTTP, código de negocio, estructura, campos relevantes y efecto observable; pruebas negativas con datos sintéticos y verificación de retiro si hay mutación.
- **¿Cómo probás SQL?** En esta práctica, SQLite aislado con fixtures conocidos para integridad y transacciones; no se consultó la base del sitio real.
- **¿Qué pasa si el pipeline pasa pero hay pruebas omitidas?** No es automáticamente un éxito funcional; se verifica la cantidad esperada de casos, los skips y los errores, y se informa el alcance.
- **¿Cuál es tu aporte y qué querés profundizar?** Decí qué revisaste y qué podés demostrar con una ejecución local. Practicá editar un caso, interpretar un fallo, explicar POM y ejecutar una consulta SQL sin asistencia antes de presentarlo como habilidad consolidada.

## Antes de la entrevista (práctica propia)

1. Abrí el README, ejecutá únicamente una prueba offline autorizada en tu copia local y explicá qué valida.
2. Elegí un caso manual, describí precondiciones, esperado, observado y prioridad.
3. En una prueba API, explicá la diferencia HTTP200 vs código de negocio; no necesitas usar una cuenta ni enviar solicitudes reales para demostrar el concepto.
4. Abrí un resultado JUnit y explicá una corrección real y una limitación no resuelta.
5. Mostrá el informe consolidado y los casos pendientes con transparencia. Si te preguntan por GitHub, indicá que está preparado para revisión y sólo compartí el enlace una vez esté publicado con autorización y accesibilidad verificadas.

Este resumen no sustituye práctica personal ni una prueba técnica de selección.
