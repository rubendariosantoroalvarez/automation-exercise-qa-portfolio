# Cuentas sintéticas: recuperación privada y control de efectos

La creación y modificación de cuentas no son parte del smoke de lectura ni de CI automático. Las pruebas Python requieren `--live --allow-write`. **Además bloquean mutaciones si no pueden crear previamente un registro local privado** para la identidad desechable de esa ejecución.

- En POSIX, `reports/private-recovery/` debe pertenecer al propietario y tener modo 0700. Cada registro JSON de fixture se crea exclusivamente con modo 0600, sin imprimir valores. Sólo se acepta un patrón generado para estas pruebas y dominio reservado. No se guardan credenciales personales. El [ciclo propio Windows V3](api-windows-v3-own-results.md) verificó 7/7 pruebas y retiro del registro al confirmar borrado/login404.
- `reports/` está fuera de Git y del ZIP de entrega. No subir registros, capturarlos, copiar su contenido a un informe ni sincronizarlos con ningún servicio.
- En Windows, chmod no demuestra una ACL privada. V3 incorpora un candidato Win32 nativo, con opt-in separado y guardas por handle, con prueba nativa local 6/6 aprobada en copia QA aislada, sin tráfico. No habilitar mutaciones Windows por defecto; requieren autorización y opt-in AE_WINDOWS_RECOVERY_OPT_IN=1 en el entorno de la ejecución, además de las guardas nativas por operación; las pruebas de lectura y SQLite no dependen de él. Ver [diseño Windows](windows-private-acl.md).
- Una creación incierta o una eliminación sin verificación no se clasifican como limpias. Ante circuito abierto, no iniciar más solicitudes automáticamente. El registro queda retenido. Después de una comprobación saludable y autorizada de lectura, el operador puede ejecutar **una vez**:

```bash
python scripts/recover_owned_account.py NOMBRE_DEL_REGISTRO.json --confirm-practice-account
```

El nombre debe corresponder a un archivo del directorio privado; se verifica propietario, permisos, origen y patrón sintético. Se verifica login propio; sólo si se confirma la identidad, se elimina esa cuenta y se verifica que ya no existe. Si la primera verificación indica que ya no está accesible, no se envía un DELETE. Cualquier error detiene la operación y retiene el registro. Esta herramienta no fue ejecutada contra el sitio en la validación inicial.

## Postman

La carpeta propia está doblemente deshabilitada por `allow_write=false` y `private_recovery_ready=false`. Antes de activarla en una sesión local privada, generar un registro con:

```bash
python scripts/prepare_postman_fixture.py
```

Este comando no usa la red. Leer el registro de manera local y asignar, en variables **locales no sincronizadas ni exportadas**, `fixture_nonce`, `fixture_email`, `fixture_password` y `fixture_state=prepared:<nonce>` según sus campos. No imprimir los valores en consola. Sólo entonces activar las dos opciones. La colección comprueba patrón y nonce, marca pending antes del alta, own sólo si el alta se confirma, deleted tras respuesta válida, y retira variables locales únicamente tras confirmar login inexistente. No reintentar ni cambiar identidad durante el flujo.

Si Postman no puede conservar variables localmente sin sincronización, mantener la carpeta de escritura bloqueada y utilizar el flujo Python con registro privado. No exportar el entorno ni la colección mientras contenga valores. Al terminar restablecer las opciones false y retirar variables del entorno local; conservar el registro hasta comprobar la ausencia del login con el procedimiento explícito anterior. No publicar esas variables. Los scripts de Postman se comprobaron sintácticamente, no ejecutaron peticiones reales.
