# V2 — separación entre contrato, observación y bloqueo

El checkpoint V1 entregado originalmente conserva SHA-256 125eb9e8cc2685afcb26bed4bbaffd2f4671e24b8d4088f8ad04ef0633c66259 y los commits locales documentados 4ce1978da39f340683d058f3b8ede9ea0cdcdd74 y f6e9d2e51830a999eefaa7fee0def64a3d4b4bdb. Ante el reinicio del entorno cloud, los objetos Git originales no estaban disponibles; se recuperó exactamente el ZIP desde el archivo guardado (hash y extracción verificados) y se creó un **nuevo commit local real** de restauración 136c814fce112637518cdda51d49fcbba569d7e0. No se falsificaron fechas ni autores anteriores ni se reescribió el resultado V1.

## Evidencia incorporada

- ZIP Windows saneado windows-evidence-sanitized-v1.zip, SHA256 0ee9c70e8aca9d4bfa21af2b630680a39179e5815e5f6af1df23bd43a917b20a, 9/9 hashes internos válidos, diez archivos permitidos. Evidencia exacta en [windows-v1](../evidence/windows-v1/); sin cuerpos, capturas, cookies, perfiles ni credenciales. API16/18, dos fallos exactos de hipótesis V1; UI001 1 fallo exacto, CMP observado, sin consentir ni confirmar.
- Manual: cinco nuevos aprobados y un bloqueo sin aserción final en segundo recorrido guiado; delta originalmente sellado SHA 745fbc7416805ce9a102b1c8135beb4712ba8f1fe848d62dbb7ab94e9cbbf128. Se fusionaron por ID sólo resultado observado, estado y evidencia. [Matriz V1](../manual/casos-v1.csv), [matriz actual](../manual/casos.csv).

## Correcciones V2

1. API-005..007: validar contrato explícito, esquema, no vacío e IDs únicos. Registrar nombre literal coincidencias/no coincidencias como hipótesis exploratoria, sin exponer cuerpos. No declarar que una falla anterior pasó.
2. CMP: detectar controles visibles exactos observados y retener sesión de prueba sin más acciones; no clicar Consentir, Gestionar opciones, Aceptar todo ni Confirmar opciones en el runner; no ocultar DOM ni aceptar preferencias. Los Page Objects verifican consentimiento claro antes de lectura/acciones esperadas. El test de nombres destacados espera texto visible real, no textContent.
3. Preservar el veto de cuentas propias Windows, no compras, no pago y no activar Place Order. CI remoto y publicación pendientes.

## Pruebas nuevas

- 7 casos locales del oráculo API V2 y 8 del guard CMP/espera visible: 15/15 aprobados. Una advertencia de pytest por parámetro de comparación vacío se corrigió y su único caso pasó 1/1 sin advertencia; no se suma de nuevo.
- Regresión focal de los tres controles previos de origen afectados: 3/3 aprobados, no sumar al total.
- Probe local de integración del hook: 1 skipped con CONSENT_BLOCKED, confirma clasificación sin navegador. No equivale a ejecución UI.
- Postman: sintaxis de 56/56 scripts, no ejecución de colección.
- Ninguna llamada pública desde el entorno V2 de desarrollo.

Los cambios V2 sólo se consideran verificados localmente. Los tres casos de búsqueda cambiados y el smoke UI V2 siguen pendientes de ejecución real. Los demás resultados V1 se conservan; no repetirlos para inflar métricas.
