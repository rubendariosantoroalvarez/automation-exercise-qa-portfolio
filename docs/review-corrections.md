# Revisión y correcciones de prepublicación

La versión base se conservó como commit local `4ce1978da39f340683d058f3b8ede9ea0cdcdd74` (sin remoto). El manifiesto de evidencia inicial API/SQL se preserva con el nombre api-sql-initial-sha256.txt: corresponde a los archivos exactos de ese commit. api-sql-final-sha256.txt registra los archivos de la versión revisada, no cambia los resultados históricos.

Cambios:

- El arnés API interrumpe el tráfico ante responseCode ausente, inválido o fuera de rango y ante disponibilidad 401/403/429/5xx, incluyendo valores envueltos en HTTP 200. No registra valores arbitrarios de cuerpos. Las comparaciones de identidad usan mensajes redactados.
- Los Page Objects verifican origen HTTPS antes de acciones y entrada de datos, distinguen intersticial con cierre visible y conservan el circuito de disponibilidad. UI-065 se detiene antes de Place Order; no se alcanza el formulario posterior.
- Las escrituras de cuenta propia requieren un registro privado previo 0700/0600 (POSIX). En Windows siguen retenidas hasta verificar ACL específicas. Ninguna identidad real se usa. La ausencia de confirmación de limpieza conserva el registro privado, sin reintentar tras circuito.
- Postman exige un nonce local preparado con recuperación previa, propiedad confirmada tras alta y verificación de login inexistente antes de retirar valores locales. Doble opt-in de escritura; no se ejecutó colección remota.
- CI no sube capturas crudas ni el directorio privado de recuperación; sólo rutas HTML/JUnit explícitas de pruebas offline/lectura. Toda evidencia publicada debe revisarse.

Resultados de las nuevas comprobaciones locales, sin tráfico:

| Comprobación | Resultado |
|---|---|
| API arnés: responseCode malformado y business availability | 6/6 aprobadas, 17 anteriores deseleccionadas |
| Framework: guard de origen y recuperación privada | 5/5 aprobadas, 8 anteriores deseleccionadas |
| Regresión focal de origen tras restringir puerto/userinfo | 3/3 aprobadas (subconjunto de las 5, **no sumar**) |
| Sintaxis JavaScript Postman | 56/56 comprobados; no demuestra ejecución Postman |
| Recolección global | 154 nodos; 63 offline seleccionables y 91 live |
| Revisión de documentos/archivos/privacidad | comprobaciones estáticas, no equivalen a ejecución remota |

Consultar [API](../evidence/api-review-run.txt), [framework](../evidence/framework-review-run.txt) y [regresión de origen](../evidence/origin-final-run.txt). Conservados los resultados originales: 17+6=23 arnés API local, 8+5=13 framework UI local, 27 SQLite aprobadas. No se repitió DB ni resto de pruebas aprobadas sin cambios.

Los 66 casos Selenium y 25 HTTP de sitio siguen pendientes de ejecución conforme a sus estados individuales. La revisión no resuelve el bloqueo de navegador ni el timeout externo. No se publica ni se declara un workflow remoto aprobado hasta una ejecución real.
