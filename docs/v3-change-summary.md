# V3 — evidencias Windows V2 y candidato de recuperación ACL

Base exacta V2: ZIP SHA-256 8c40d77e718b8aee351bbfcd61b4ed6f2133f3f125111dc25af85dbcdf6130fd, commit a31f3938f11d7ec028d98ae20abc0f7dbe95af0e. V1 y V2 anteriores conservados. 

## Resultados incorporados

El ZIP saneado windows-evidence-sanitized-v2.zip (SHA-256 3282364312d90e744690cdaf10fe2487065cb90c0c8b204a1ea53b1843014b3b) contiene seis entradas, cinco hashes internos válidos. Se incorporó sin alterar texto ni XML en evidence/windows-v2. Sin capturas, cookies, perfiles, HTML bruto, cuerpos API ni credenciales.

- Cambios API005/006/007: 3/3 PASS real Windows V2, HTTP/business200, 4,73 s. Resultado público actualizado: 18/18 únicos con evidencia del contrato actual (15 sin cambio V1 + 3 V2). **No un único run** y no se borran dos fallos V1 de hipótesis lexical.
- UI001 Windows V2: 1 skipped por CONSENT_BLOCKED, no consentimiento, quit normal, 21,03 s. No es aprobación funcional; fallo V1 exacto preservado y otros 65 UI sin ejecución.
- Matrices anteriores conservadas, estados actualizados sólo para las filas con nueva evidencia. Manual sin nuevos intentos respecto a V2.

## Candidato Windows ACL

Nuevos módulos y script de comprobación local; ver [diseño](windows-private-acl.md). 20/20 pruebas de política offline, más 2/2 regresión focal POSIX ya contabilizada antes (no sumar). No se declara prueba nativa Windows por el hecho de que los stubs/política pasen. La copia candidata Windows se preparó con 5/5 hashes, pero el probe nativo se retuvo antes de ejecución por intercambio de memoria creciente. Se mantiene el veto de cuenta propia a la espera de esa prueba y autorización; el entorno variable AE_WINDOWS_RECOVERY_OPT_IN es opt-in adicional, nunca prueba por sí mismo.

No se ejecutó tráfico desde cloud, ni compras, ni cambios de ACL de archivos/ancestros existentes, ni publicación.
