# Guía práctica de entrevista — QA Junior

Automation Exercise es un **proyecto de portfolio sobre un sitio de práctica**, no una relación laboral con el proveedor. Antes de presentarlo, ejecutá el código, revisá el informe vigente y ensayá explicar una decisión con tus propias palabras. No afirmes que diseñaste o ejecutaste personalmente un caso que no hiciste.

## 1. Presentación del proyecto en 45 segundos

«El portfolio aborda pruebas de un comercio electrónico de práctica en cuatro niveles: diseño manual, UI con Selenium, contrato API con Requests/Postman y validaciones SQLite locales. La matriz manual relaciona requisito, técnica y caso; el código automatizado separa acciones de páginas de las aserciones. Se manejan datos sintéticos, la ejecución externa es limitada y las evidencias no incluyen credenciales. GitHub Actions define comprobaciones repetibles. Distingo lo diseñado, lo realmente ejecutado y lo bloqueado; una colección grande no equivale a aprobación.»

Personalizá esta presentación con aquello que revisaste y ejecutaste efectivamente. Informá números sólo a partir del informe final y sus evidencias. No atribuyas a la suite cobertura total de la aplicación.

## 2. Arquitectura: leer la carpeta como un mapa

```text
manual/                  casos, matriz, evidencias y charters
pages/                   Page Objects para home, catálogo, auth, carrito
support/                 configuración, datos y ciclo de fixtures propias
tests/ui/                aserciones sobre flujos de navegador
api/                     cliente HTTP y contratos
tests/api/               pruebas de API pública y cuentas de prueba
postman/                 colección importable
db/                      esquema/consultas/fixtures sintéticos SQLite
tests/db/                pruebas de integridad, transacción, rollback
.github/workflows/       pipeline y artefactos
docs/                    informes, plan, explicación y guía
```

Abrí los archivos reales para verificar la implementación final. Evitá memorizar un listado de nombres que podría cambiar.

**POM (Page Object Model):** cada clase modela acciones observables de una pantalla, por ejemplo abrir catálogo o agregar una tarjeta. Una prueba lee los resultados y decide qué afirmar. Un cambio de selector se corrige en una página, no necesariamente en decenas de tests.

En `pages/base.py` el objeto Page recibe un WebDriver. Sus utilidades `visible()`, `click()`, `fill()` y `wait_path()` separan localización, interacción y sincronización; `WebDriverWait` limita la espera. `dismiss_vignette()` actúa sólo ante el control explícito de anuncio; no borra overlays ni desactiva mecanismos del sitio. El test no debe afirmar éxito hasta observar el destino.

Ejemplo didáctico (pseudocódigo; adaptar a los nombres concretos del repositorio):

```python
page = CatalogPage(driver)  # Clase de ejemplo
page.visit("/products")
expected = page.first_product_info()
page.open_product(expected["id"])
assert page.name() == expected["name"]
assert page.price() == expected["price"]
```

**Selenium WebDriver** envía acciones al navegador mediante un driver. El navegador puede comportarse diferente sin interfaz (headless). Un fallo al iniciar driver es un impedimento de entorno, no un fallo del e-commerce. Si una suite fue recolectada con éxito pero no abrió navegador, no fue validada en UI.

**Pytest** descubre funciones de prueba, aplica fixtures y produce reportes. En el repositorio, `tests/ui/conftest.py` administra sesión de navegador y aislamiento de las pruebas, y la fixture de cuenta temporal crea y limpia sólo una cuenta propia. La limpieza tiene que verificarse aun ante fallo. La parametrización sirve cuando un mismo comportamiento tiene varias particiones significativas, no para contar aserciones repetidas como pruebas distintas.

## 3. Testing manual: diseñá antes de ejecutar

Un caso describe precondiciones, datos, pasos, resultados esperados y resultado real. Un requisito expresa lo que se debe comprobar. La matriz hace visible qué requisito cubre qué casos (leer `manual/trazabilidad.csv`). El estado NO_EJECUTADO no es igual a FALLIDO.

**Smoke:** conjunto pequeño para detectar si lo esencial funciona. **Regresión:** comprobar que un cambio no rompió flujos anteriores. **Retest:** volver a ejecutar específicamente un defecto corregido. **Exploratorio:** probar con misión y notas; requiere criterio, no hacer clic sin plan.

**Ejemplo de particiones:** login válido, credencial incorrecta, dato obligatorio vacío. No elegir cien correos ajenos: una fixture propia y datos sintéticos bastan.  
**Ejemplo de valor límite:** cantidad mínima 1, límite inferior inválido propuesto 0, cantidad negativa -1 y valor 2 inmediatamente superior; no inventar un máximo de negocio.  
**Tabla de decisión:** si anónimo y carrito no vacío, solicitar autenticación; si autenticado y carrito con productos, mostrar revisión. Nunca confirmar una compra real.  
**Transición de estado:** carrito vacío → agregar → quitar → vacío. Verificar identidad y cantidad en cada transición.

**Ejercicio:**
1. Elegí M-053 y M-054 en el catálogo manual; escribí el oráculo de cada uno.
2. ¿Qué evidencia necesitarías si el servidor permite 0? ¿Está documentada la regla o es una propuesta?
3. Redactá un reporte sólo después de reproducir la discrepancia. Usá la [plantilla Jira](../manual/defecto-jira.md).
4. Explicá por qué el intersticial OBS-01 no constituye, por sí mismo, un bug de catálogo.

**Respuesta razonada:** 0 es un negativo basado en el límite inferior propuesto para unidades. Si no está exigido por contrato, primero contrastar comportamiento UI/importe y consultar criterio; no emitir un defecto confirmado sin oráculo. La publicidad tuvo control de cierre y el flujo continuó, por lo que corresponde riesgo de entorno.

## 4. API: Postman y Python Requests

La [API de práctica](https://automationexercise.com/api_list) publica métodos y parámetros. El cliente `api/client.py` utiliza HTTPS, lista cerrada de endpoints documentados, timeout, ritmo serial, presupuesto de solicitudes y salida de seguridad ante indisponibilidad. No registra credenciales ni cuerpos de cuenta completos.

**Dos niveles de código de respuesta:** el status HTTP informa la capa transporte/protocolo; un cuerpo JSON puede incluir `responseCode` que expresa el resultado funcional. Una API de práctica puede devolver HTTP 200 con `responseCode` de error. Validalos por separado contra su contrato.

Ejemplos:
- GET lista productos: comprobar código funcional, JSON, campos y tipos, no sólo que la respuesta esté presente.
- Búsqueda sin parámetro: verificar tratamiento del dato ausente documentado, respuesta de error y estructura. No enviar payloads abusivos.
- Actualizar/eliminar cuenta: sólo fixture propia verificada; limpieza en finally, no reutilizar datos reales.

**Ejercicio Postman:** importar la colección del repositorio y elegir primero una llamada de sólo lectura autorizada. Identificar endpoint, método y el script de test. Comparar HTTP y código JSON. No configurar variables con credenciales personales y no ejecutar toda la colección de forma automática sin entender operaciones.

**Ejercicio Python:** leer `assert_contract` del cliente y explicar la condición de ambos códigos. Cambiá en un ejemplo local una respuesta sintética para comprobar que una discrepancia se detecta; no alteres el proveedor para inducir un fallo.

```python
# Ejercicio local, no solicitud HTTP
payload = {"responseCode": 400, "message": "dato requerido"}
assert isinstance(payload, dict)
assert payload["responseCode"] == 400
```

## 5. SQLite: base de datos del laboratorio, no la del sitio

El laboratorio `db/` modela comercio electrónico con datos sintéticos, restricciones y transacciones. `schema.sql` define tablas y claves; `seed.sql` provee datos; `queries.sql` incorpora consultas reproducibles. No afirma acceso a bases internas de Automation Exercise. En `tests/db` se validan integridad, reglas de stock y rollback.

Preguntas importantes:
- **PRIMARY KEY** identifica fila.
- **FOREIGN KEY** evita referencias huérfanas cuando la aplicación/SQLite activa su validación.
- **UNIQUE** impide duplicados según una clave de negocio.
- **CHECK** limita dominio (cantidad, precio, stock).
- **JOIN** combina filas por relación; distinguir INNER y LEFT.
- **GROUP BY** agrupa para métricas; las funciones SUM/COUNT son agregadas.
- **CRUD**: INSERT/SELECT/UPDATE/DELETE.
- **Transacción**: conjunto indivisible; commit si todo funciona, rollback si falla algo.
- **Importes**: representación entera en centavos evita errores de redondeo binario de floats.

Ejercicios en base local de memoria, sólo esquema sintético (no requerir nombres exactos del código):

```sql
CREATE TABLE cart_line(id INTEGER PRIMARY KEY,
                       quantity INTEGER NOT NULL CHECK(quantity > 0),
                       unit_cents INTEGER NOT NULL CHECK(unit_cents >= 0));
INSERT INTO cart_line VALUES (1, 2, 500);
INSERT INTO cart_line VALUES (2, 1, 400);
SELECT SUM(quantity * unit_cents) AS total_cents FROM cart_line;
UPDATE cart_line SET quantity = 3 WHERE id = 1;
DELETE FROM cart_line WHERE id = 2;
```

Resultados esperados: total inicial 1400 centavos; después de actualización y eliminación, 1500 centavos. Para reproducir prueba de rollback: iniciar transacción, modificar una línea válida, provocar violación del CHECK en otra, hacer rollback y comprobar que la primera no cambió. No hacer esto sobre base de datos externa.

## 6. CI/CD y evidencias

En el workflow vigente `.github/workflows/qa.yml`, sólo un dispatch manual autorizado puede instalar las dependencias fijadas, recolectar y ejecutar pruebas offline. No dispara en push/PR ni tiene jobs live. Los artefactos explícitos contienen reportes offline HTML/JUnit. La definición de YAML no demuestra un run de GitHub Actions exitoso: verificar el run, SHA y archivos después de recibir autorización expresa separada.

Ejercicios:
1. Crear entorno virtual temporal local.
2. Instalar según README y versionado del proyecto.
3. Ejecutar colección con `python -m pytest --collect-only -q`.
4. Ejecutar el bloque offline con las opciones indicadas por README y workflow; no lanzar suite externa antes de revisar límites.
5. Descargar reporte HTML si existe; buscar resumen y evidencia de cada prueba.
6. Si un test falla, leer el stacktrace sin exponer nombres de cuenta, capturas sensibles ni tokens.
7. Si la CI da verde con sólo pruebas offline, ¿qué afirmás? Que dichas pruebas pasaron para ese SHA, **no** que todos los escenarios externos fueron ejecutados.

## 7. Preguntas frecuentes y respuestas con criterio

**¿Cómo decidirías qué automatizar?** Flujos repetibles, de alto riesgo y oráculo estable; empezar smoke. Explorar manualmente cambios frecuentes o escenarios ambiguos. Evaluar coste de mantenimiento y no automatizar compras o datos reales.

**¿Qué es una prueba flaky?** Resultado que cambia sin cambio funcional confirmado. Posibles causas: espera incorrecta, datos compartidos, publicidad, red. Reproducir de forma acotada, capturar evidencia, aislar causa y corregir el test/entorno; no agregar sleeps enormes o retries para ocultar el síntoma.

**¿Test case vs test scenario?** Escenario es objetivo de alto nivel; caso tiene precondiciones, pasos y resultado esperado específico.

**¿Prioridad vs severidad?** Urgencia de corregir vs impacto. Una etiqueta visual podría tener prioridad alta si afecta una campaña, aunque severidad técnica baja. No inventar ejemplos observados.

**¿Cómo manejarías credenciales?** Generar fixture única de prueba, environment/secret store cuando aplique, no imprimirla ni subirla a Git, limpiar sólo propios; nunca capturar PII.

**¿Qué diferencia hay entre assertion y wait?** Wait sincroniza con condiciones; assertion contrasta comportamiento esperado. Una espera que venció necesita diagnóstico: no prueba automáticamente un defecto del producto.

**¿Qué pruebas ejecutarías después de un cambio de carrito?** Smoke de catálogo y carrito, añadir A/B, cantidad, quitar línea, carrito vacío, persistencia al navegar/login, revisión y consistencia de totales; API si existe contrato correspondiente.

**¿Qué reportar si 86 casos manuales se diseñaron y 10 se observaron?** 86 diseñados, 10 evaluados y 10 aprobados, 76 pendientes: 11,63 % de cobertura de ejecución, no 100 % de todo el producto. Los números corresponden al primer registro y pueden cambiar con ejecución nueva.

**¿Qué hacés si un requisito no está definido?** Aclarar con producto; registrar exploración/criterio propuesto y reservar severidad hasta tener oráculo. No inventar comportamiento contractual.

**¿Qué significa integridad referencial y rollback?** Un registro hijo no debe apuntar a un padre ausente; si una transacción falla, se restaura estado previo para que stock, carrito y orden no queden inconsistentes.

**¿Cómo acreditarías que GitHub Actions funciona?** Abrir un run real, vincular commit, resultado y artifact. Mostrar YAML solamente demuestra configuración, no ejecución. Explicar qué se probó en offline y qué en web de práctica.

## 8. Checklist antes de la entrevista

- [ ] Puedo navegar el proyecto sin leer una presentación preparada.
- [ ] Ejecuté al menos una comprobación offline personalmente y sé leer el resultado.
- [ ] Sé explicar el caso de carrito vacío y un negativo de cantidad.
- [ ] Puedo describir una fixture, un POM y un ejemplo de espera explícita.
- [ ] Distingo status HTTP de código funcional.
- [ ] Puedo escribir SELECT, JOIN y GROUP BY y explicar rollback con ejemplo.
- [ ] Sé qué evidencias reales existen, qué casos no se ejecutaron y por qué.
- [ ] Conozco el estado actual de publicación y CI; no afirmo ejecución no verificada.
- [ ] No uso datos personales ni atribuyo al proyecto experiencia profesional que no representa.

## Aprendizajes del incremento Windows/V2

**¿Cómo distinguís una hipótesis de un requisito?** En Windows dos búsquedas V1 fallaron al exigir que todos los nombres incluyeran literalmente el término, aunque código y estructura esperada estaban presentes. La documentación no especificaba esa semántica. Conservo el fallo, separo el requisito documentado de la observación lexical y vuelvo a probar únicamente los casos cuyo oráculo cambió. Esto no demuestra un defecto ni convierte el resultado antiguo en aprobado.

**¿Qué hacés si un consentimiento bloquea el navegador?** Registro el control visible, no otorgo consentimiento ni oculto el diálogo. Si no hay rechazo inequívoco autorizado, marco el caso bloqueado y preservo la prueba inicial. Compruebo localmente que la detección y espera de texto visible actúan sin interacción. No atribuyo texto DOM a contenido visible ni digo que se aprobó Selenium hasta ejecutarlo realmente.

**¿Cómo quedaron las métricas V2?** 86 diseños manuales, 15 objetivos observados aprobados, 1 intento bloqueado y 70 no ejecutados. API Windows V1: 16/18 públicos aprobados y 2 fallidos por hipótesis; V2 revalidó 3/3 casos modificados, dejando 18 públicos con evidencia vigente (15 V1 + 3 V2). UI V2 fue bloqueado/omitido por CMP, no aprobado. 98 controles locales aprobados en conjuntos distintos, incluida política ACL simulada que no sustituye prueba nativa. Especificá siempre la versión y el denominador.

[Resumen profesional breve para entrevista](resumen-entrevista-qa.md): presentación oral, ejemplos STAR basados en evidencia y práctica personal necesaria.
