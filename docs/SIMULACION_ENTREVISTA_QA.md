# Simulación de entrevista técnica
## QA Manual y QA Automation Junior — Automation Exercise

**Cómo usarla:** contestá primero sin leer la respuesta modelo. Después compará e intentá explicar con tus palabras un ejemplo del portfolio. Es un proyecto de práctica elaborado con asistencia de IA, no una experiencia laboral que no puedas acreditar. No memorices números de pruebas sin saber qué significan. La matriz y el informe consolidado son la fuente de evidencia.

## Presentación personal (60–90 segundos)

**Entrevistador:** Contame sobre vos y tu proyecto de QA.

**Respuesta modelo:** Estoy formándome en aseguramiento de calidad manual y automatizado. Trabajé en un portfolio de una tienda de entrenamiento con asistencia de IA, diseñando casos trazables, revisando resultados, automatizando flujos con Python, Selenium y Pytest, y contrastando contratos REST con Requests. Usé SQLite para pruebas independientes de integridad y consultas y preparé una colección Postman y un workflow de CI. Me interesa entender por qué falla una prueba: conservar evidencia, separar fallos del producto de problemas del script y no convertir un bloqueo en una aprobación. Puedo mostrar el caso del segundo producto del carrito, donde el nombre visible difería en los espacios, pero la identidad, el precio, la cantidad y el importe coincidían.

**Repregunta:** ¿Lo hiciste solo? No. Es un proyecto de práctica asistido por IA; puedo explicar el diseño, los criterios, las evidencias y reproducir los pasos seguros. No lo presentaría como trabajo comercial ni diría que ejecuté manualmente casos que fueron observaciones guiadas.

## QA Manual

### 1. ¿Qué diferencia hay entre verificar y validar?
Verificar es comprobar que el resultado cumple un requisito o contrato; validar es comprobar que satisface la necesidad en condiciones representativas. Por ejemplo, comprobar el cálculo del carrito frente al precio y cantidad valida una expectativa funcional concreta. Que el script compile o que Pytest recolecte un nodo sólo verifica condiciones técnicas, no el funcionamiento del sitio entero.

### 2. ¿Cómo diseñás un caso de prueba?
Defino ID, objetivo, requisito, precondiciones, datos, pasos, resultado esperado y criterio de aprobación. Al ejecutar registro resultado observado, estado y evidencia. En el portfolio hay 86 casos manuales con trazabilidad; no todos fueron ejecutados.

### 3. ¿Qué diferencia hay entre severidad y prioridad?
Severidad mide impacto del problema; prioridad ordena cuándo atenderlo. Un importe equivocado podría afectar directamente cobros y ser de alta severidad. Una diferencia de espacios en un título, con ID y cálculo correctos, no demuestra ese impacto. La clasificaría inicialmente como discrepancia textual hasta confirmar requisitos y alcance.

### 4. ¿Qué es una prueba positiva, negativa y de límite?
Positiva: login con identidad propia válida. Negativa: campos obligatorios vacíos, email malformado o credenciales sintéticas incorrectas; se verifica que no haya autenticación indebida. Límite: cantidades de carrito 1, 2, 4 y 10 en los casos verificados; valores inválidos requieren un oráculo explícito, no suponer que todo resultado es defecto.

### 5. ¿Cuándo un caso queda bloqueado?
Cuando una dependencia impide comprobar el requisito con seguridad o evidencia suficiente. UI057 se bloqueó porque no se pudo verificar la asociación del control de invitación al modal. No forcé el click; la sesión propia se recuperó y verificó vacía. No es un fallo funcional confirmado ni un PASS. UI064 ofrece otro ejemplo: checkout autenticado de cuenta sintética, control de destino no verificable antes de click. Se retira únicamente la línea propia, logout y delete con doble404; el caso sigue bloqueado, y no se ejecuta UI065 con idéntica precondición. El cierre global real confirmó cero perfiles, registros y procesos QA.

### 6. ¿Qué harías si te piden 100% de aprobación?
Explicaría el riesgo de convertir una métrica en objetivo. Reportaría aprobados, fallados, bloqueados y pendientes, separando las capas y los reintentos históricos. Corregiría sólo errores demostrados del test y volvería a ejecutar los afectados. No cambiaría lo esperado únicamente para pasar.

## Python y Pytest

### 7. ¿Por qué Python para automatización?
Tiene sintaxis legible, ecosistema de pruebas y bibliotecas como Selenium y Requests. Pytest facilita fixtures, parametrización, marcadores y reportes. La suite organiza páginas, cliente API, datos y políticas en módulos separados, evitando repetir interacción entre pruebas.

### 8. ¿Qué es una fixture? ¿Por qué usarla?
Prepara una dependencia para un test y puede liberar recursos al finalizar. En el portfolio hay fixtures de navegador y datos sintéticos, con limpieza verificada antes de retirar perfil o registro privado. Si la limpieza no puede confirmarse, no se disfraza el resultado: se conserva recuperación local y se detiene el siguiente caso.

### 9. ¿Cómo parametrizarías una prueba?
Usaría una función con distintos conjuntos de parámetros, por ejemplo cantidad y total esperado, con IDs diferenciados. Cada resultado se registra individualmente. No copiaría idéntico código para cada cantidad ni consideraría que cuatro parámetros equivalen a cuatro dominios distintos.

### 10. ¿Qué significa que Pytest colectó 66 UI?
Identificó 66 nodos diseñados, no que todos se ejecutaron. Los estados de JUnit y la matriz muestran lo que realmente se comprobó. Un skip o un exit 0 con casos omitidos no acredita aprobación.

## Selenium y Page Object Model

### 11. ¿Qué aporta Page Object Model?
Encapsula locators y acciones en objetos de página (Auth, Detail, Cart, Checkout). Los tests expresan el objetivo de negocio y no se llenan de selectores repetidos. Facilita mantenimiento al cambiar la interfaz y diagnósticos precisos.

### 12. ¿Qué diferencia hay entre espera implícita, explícita y sleep?
Una espera explícita comprueba una condición concreta, como elemento visible o ruta esperada, antes de actuar. Una espera fija duerme aunque la condición ya esté disponible y puede fallar en equipos lentos. En el proyecto hay esperas explícitas; las pausas de ritmo limitan tráfico y no sustituyen precondiciones.

### 13. ¿Cómo elegirías un locator?
Prefiero atributos estables como data-qa, identificadores y estructura semántica. Confirmo unicidad, asociación al formulario o contenedor y que el elemento realmente sea visible/activo antes de efectos. Si aparece un intersticial o un elemento de propiedad incierta, no hago click automático mediante JavaScript para saltarlo.

### 14. ¿Cómo diagnosticás una prueba inestable?
Reviso el punto exacto del fallo, ruta, dato esperado, dato observado, estado y disponibilidad. Aíslo una causa y cambio sólo lo demostrado. El caso UI051 primero falló por un guard modal y después por una comparación textual; son problemas diferentes, no una sola causa. Mantengo evidencias de cada versión.

### 15. Explicá el posible falso positivo de UI051 (respuesta STAR).
Situación: tras agregar dos productos, falló una tupla de nombre/importe del segundo. Tarea: comprobar si era un error funcional o comparación del script. Acción: aislé los cuatro campos, identidad por ID2/enlaces y control ID1. Vi nombre de detalle "Men  Tshirt" con dos espacios y carrito "Men Tshirt" con uno, precio 400, cantidad 2, total 800 en ambos. El requisito oficial pide productos y números correctos, no espacios internos idénticos. Con asistencia, se corrigió sólo equivalencia de espacios del nombre completo de ID2, conservando el resto exacto y el fallo histórico. Resultado: V36 aprobó, pero aquella variación raw no reapareció; no afirmo que el sitio se corrigió ni que la normalización fue necesaria en ese run. Es un ejemplo de posible falso positivo y de registro antes/después.

**Repregunta:** ¿Por qué no normalizar todo? Porque el texto adicional de otros casos (sufijos visibles) no es una diferencia de espacios. El criterio debe conservar tokens y no eliminar información para forzar aprobación.

## API REST y Postman

### 16. ¿Qué métodos HTTP conocés?
GET consulta; POST suele crear o ejecutar una operación; PUT actualiza una representación; DELETE elimina. Confirmo el método y contrato de la API concreta. El código de transporte no es siempre suficiente: Automation Exercise devuelve HTTP200 envolviendo responseCode de negocio, incluidos 404 o 405.

### 17. ¿Qué comprobás en una respuesta API?
Estado HTTP y de negocio según documentación, esquema/tipos, campos esperados, identidad propia, respuesta del caso positivo o negativo y efecto verificable. Evito inferir una creación/borrado por un mensaje aislado. No registro tokens, passwords o payload privados.

### 18. ¿Qué ocurrió con las búsquedas API?
En V1 hubo dos fallos por exigir coincidencia literal en el nombre de todos los resultados. El contrato de búsqueda no especificaba esa condición literal. V2 separó el contrato de la observación exploratoria y revalidó tres casos afectados. Los 25 contratos originales tienen evidencia vigente acumulada; no digo que los 25 pasaron juntos en una sola corrida.

### 19. ¿Cómo demostrarías que una cuenta de prueba se eliminó?
Uso sólo una identidad sintética propia con autorización y recuperación privada. Verifico propiedad, hago una eliminación normal y compruebo ausencia. En el run V3 real se verificó delete200 y verifyLogin404; el criterio futuro adicional de detalle404 se implementó posteriormente, no se afirma que se ejecutó en ese run. UI059 sí verificó ambos 404 para demostrar que no se creó cuenta en su primera etapa.

### 20. ¿Usaste Postman?
Preparé una colección importable, con variables y scripts de aserción. Su sintaxis se verificó; no afirmo una corrida del runtime de Postman que no ocurrió. La evidencia real API viene de Requests/Pytest. En una entrevista puedo importar la colección, explicar cada assert y ejecutar sólo consultas de práctica autorizadas.

## SQL

### 21. ¿Qué distingue INNER JOIN de LEFT JOIN?
INNER JOIN trae coincidencias de ambas tablas. LEFT JOIN conserva las filas de la tabla izquierda aun sin coincidencia, con NULL en los campos de la derecha. Puedo usar LEFT JOIN para detectar clientes sin pedidos en una base sintética, y una consulta GROUP BY para contar pedidos por cliente.

### 22. ¿Qué es una clave primaria y una foránea?
La primaria identifica una fila de forma única. La foránea representa una relación e impide referencias huérfanas cuando se habilita integridad. En SQLite se comprobaron restricciones, integridad, agregaciones y transacciones en un laboratorio aislado, no en la base real del sitio.

### 23. ¿Cómo compararías el total de una orden?
Agrupo líneas por orden y calculo SUM(unit_price * quantity), comparando con el total esperado según el modelo y reglas de impuestos/descuentos. No supongo reglas no documentadas. La consulta en SQLite es una validación independiente sintética y no acredita la persistencia interna del sitio.

## Jira, gestión de defectos y CI

### 24. ¿Qué incluye un buen reporte de error?
Título claro, ambiente, versión, prerequisitos, datos no sensibles, pasos, resultado esperado y actual, frecuencia, impacto, evidencia y estado de investigación. Distinguiría un fallo de prueba de un defecto confirmado. El portfolio incluye una plantilla estilo Jira y dossier de hallazgos; no afirmo que un ticket se haya creado en un Jira real.

### 25. ¿Qué pondrías en Jira para UI051?
Título: "Diferencia de espacios en nombre visible del mismo producto ID2 entre detalle y carrito". Esperado: identidad y valores funcionales coincidentes. Actual: nombre con dos espacios frente a uno, ID2, unitario 400, cantidad 2, total 800 iguales. Adjuntaría evidencia antes/después y describiría posible falso positivo de aserción exacta. La causa del marcado permanece desconocida. No marcaría defecto funcional del importe ni abriría un incidente de cobro ficticio.

### 26. ¿Qué es CI y cómo lo usaste?
Integración continua verifica cambios automáticamente: instalación de dependencias, colección, integridad y pruebas locales; los reportes registran resultados. Preparé GitHub Actions con permisos mínimos y sin escrituras/remoto por defecto. Se comprobó localmente estructura, selección y gate JUnit; el workflow hospedado no se ejecutó porque publicación está bloqueada. Un badge sin run no es evidencia.

### 27. ¿Qué harías en tu primer día como QA Junior?
Preguntaría cuáles son los flujos críticos, requisitos, ambientes, datos de prueba y criterios de aceptación. Me familiarizaría con el tracker y la suite, haría smoke acotado y reproduciría defectos existentes con evidencia. No tocaría producción ni asumiría que un fallo en un test implica automáticamente un bug.

## Cierre: preguntas al entrevistador

- ¿Cómo organizan los casos, la trazabilidad y los criterios de aceptación?
- ¿Qué proporción de las pruebas se automatiza y cuáles prefieren manuales?
- ¿Cómo se manejan los datos de prueba, ambientes y limpieza de efectos?
- ¿Cómo se revisan los falsos positivos, la estabilidad y los fallos de CI?
- ¿Qué esperan que aprenda un QA Junior en los primeros tres meses?

Prepará para mostrar el informe consolidado, la matriz y un ejemplo de código POM, una aserción API y SQL local. Si una cifra o causa no está confirmada, di "no verificado" y explicá el próximo paso seguro.

## Tus notas para practicar

Elegí tres ejemplos que puedas reproducir y explicá qué comprobaste, qué no pudiste probar y cómo defenderías el resultado ante un equipo.

1. Mi ejemplo manual: _______________________________________
2. Mi ejemplo de automatización: _______________________________
3. Mi ejemplo de API o SQL: ___________________________________
4. Una limitación que comunicaría: ______________________________
5. Una pregunta técnica que quiero repasar: _______________________
