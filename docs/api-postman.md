# Colección Postman

Importar postman/automation-exercise.postman_collection.json (v2.1). La colección es exportable, sin valores de credenciales reales. Los 25 casos tienen 27 peticiones porque actualización y eliminación requieren confirmación posterior. Se validó la estructura JSON y conteos; no se ha ejecutado Postman/Newman.

1. Mantener base_url como https://automationexercise.com, allow_write=false y private_recovery_ready=false.
2. Correr solamente la carpeta pública, 1 iteración, demora de 2000 ms entre peticiones, sin paralelismo; detener ante 429/5xx o problema de red.
3. Para practicar altas y bajas, seguir primero el [protocolo de recuperación privada](private-recovery.md): registro sintético preparado, nonce y variables locales no sincronizadas, doble opt-in. Ejecutar sólo la carpeta Synthetic owned account completa, en orden, 1 iteración, demora mínima 2000 ms. El alta debe confirmar 201; las operaciones restantes requieren ese mismo marcador de propiedad. Volver a ambas opciones false al terminar.
4. Si se interrumpe el flujo antes de borrar, conservar de forma local la identidad del fixture y usar exclusivamente el endpoint de eliminación de esa cuenta; no publicar los valores generados. No automatizar reintentos.
5. Examinar por separado el status HTTP y responseCode del JSON en las pruebas; los datos de negocio pueden envolver errores en HTTP 200.
6. No enviar cuentas existentes, datos personales, transacciones reales ni capturas con credenciales.

La colección se genera de manera determinista a partir de api/build_postman.py (sin tráfico). Se comprobó sintaxis de sus 56 scripts originales y de la versión futura ampliada (58 scripts) con Node; esto no equivale a una ejecución Postman. Las pruebas de Requests/Pytest aplican automáticamente el límite temporal y circuito de disponibilidad; en Postman el operador debe seguir la demora y detener la ejecución conforme a esta política.

En V2, las búsquedas API-005..007 validan lista no vacía, esquema e IDs únicos. El conteo de coincidencias literales de nombre se registra como observación exploratoria agregada, no como criterio contractual no documentado. Los fallos Windows V1 permanecen sin reclasificar; ver [informe de ejecución](api-windows-v1-results.md).
