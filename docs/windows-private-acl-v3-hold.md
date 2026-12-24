# Candidato V3 — recuperación privada Windows

**Estado:** implementación candidata con pruebas locales de política, **no prueba nativa Windows todavía**. El flujo de cuenta propia Windows mantiene veto hasta que el probe local nativo compruebe el descriptor real y las operaciones de archivo sobre una copia aislada de QA. Las 20 pruebas de política en Linux no declaran una ACL Windows aprobada. La copia Windows del candidato de cinco archivos fue preparada con manifiesto verificado; el probe nativo quedó retenido antes de ejecución por el guard de intercambio de memoria. No hubo creación de registros del probe, cambios de ACL ni tráfico.

## Decisión de diseño

No se usa chmod 0600 para prometer privacidad en Windows. No se modifica la ACL de la unidad, de la carpeta de usuario, del proyecto existente ni de los directorios ancestros. Se crea exclusivamente un directorio privado nuevo dentro de la copia QA y archivos nuevos con descriptores explícitos. El padre debe existir y no puede contener reparse points. Se restringe a ruta absoluta local de disco fijo NTFS, persistencia ACL requerida, sin UNC, ADS, reparse points, hardlinks de archivo ni directorios fuera de la copia de proyecto.

El código candidato de support/windows_recovery.py utiliza APIs Win32 mediante ctypes:

- Identifica el SID del token de usuario del proceso; rechaza impersonación de hilo.
- CreateDirectoryW/CreateFileW reciben un descriptor de seguridad al crear el objeto: propietario actual, DACL protegida (sin herencia), una única ACE explícita de acceso completo para ese SID. No se concede acceso a otros principales ni se toma posesión de un objeto existente. El handle no es heredable.
- GetSecurityInfo por handle, GetSecurityDescriptorControl, GetAclInformation y GetAce vuelven a comprobar propietario, protección del DACL, presencia, una sola ACE, tipo, flags, máscara y SID exactos. El directorio se mantiene abierto sin share-delete durante la operación. Verificación adicional de ruta final e identidad de disco.
- Antes de escribir se verifica ACL de archivo y directorio mediante handles; se utiliza creación exclusiva, escritura, flush y lectura exacta, y se revalida la seguridad. Si no se confirma, se detiene antes de mutar la cuenta.
- Leer y retirar un registro exige la misma comprobación nativa; retirada mediante handle, con identidad de archivo y digest exactos. Nunca borrar a partir de una ruta no comprobada.
- Sólo se admiten registros sintéticos del laboratorio. Nada de credenciales reales, logs de SID/contraseña, cuentas personales, cambios de permisos globales o modificación de archivos preexistentes para volverlos privados.

No se promete defensa frente a un administrador privilegiado, el mismo usuario autorizado, o software con privilegios de respaldo. Tampoco se toma una variable de entorno como prueba: el guard nativo se ejecuta en cada operación.

Fuentes de interfaz: [CreateFileW](https://learn.microsoft.com/windows/win32/api/fileapi/nf-fileapi-createfilew), [GetSecurityInfo](https://learn.microsoft.com/windows/win32/api/aclapi/nf-aclapi-getsecurityinfo), [Security descriptor control](https://learn.microsoft.com/windows/win32/secauthz/security-descriptor-control), [GetAclInformation](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-getaclinformation), [GetAce](https://learn.microsoft.com/windows/win32/api/securitybaseapi/nf-securitybaseapi-getace), [SDDL](https://learn.microsoft.com/windows/win32/secauthz/security-descriptor-string-format). La validación funcional de esa integración requiere la ejecución nativa; las fuentes sólo respaldan el diseño de interfaces.

## Auditoría local sin red

En una copia QA independiente Windows, desde la raíz, con Python y dependencias de este proyecto:

    python scripts/check_windows_recovery_acl.py --confirm-local-only

El probe crea únicamente dos carpetas nuevas bajo reports/ y registros/markers locales propios. Espera seis condiciones: opt-in inicialmente bloqueado antes de crear; descriptor de carpeta y archivo exacto más lectura; rechazo de retirada con digest distinto; retirada mediante handle verificado; rechazo de carpeta default no protegida antes de escribir; rechazo de archivo default inert antes de leer. El script no llama al sitio, no crea cuentas, restaura la variable de proceso y no informa contraseñas ni SID. Ante fallo, no forzar limpieza y conservar evidencia privada. No habilitar tráfico de mutación.

Pruebas de política offline: [20/20 en Linux](../evidence/windows-acl-policy-run.txt), descriptor exacto, rechazo de propietario/ACE/máscara/flags no coincidentes, rutas inválidas, ausencia de opt-in, plataforma no compatible. [Regresión POSIX](../evidence/v3-posix-regression.txt) del almacenamiento privado anterior; no repetir conteo.

## Condición de reanudación

El opt-in explícito AE_WINDOWS_RECOVERY_OPT_IN=1 es necesario además de --live --allow-write, pero no suficiente: se revalida la ACL nativa en cada archivo. Actualmente el candidato NO debe usarse para cuentas propias Windows hasta evidencia nativa y autorización de ejecución. Si el probe pasa, efectuar exclusivamente un flujo corto sobre una identidad sintética propia, sin compras, con recuperación privada previa y comprobación de ausencia tras borrar. No ejecutar UI de mutación mientras CMP esté bloqueado. Cualquier fallo conserva el registro privado y no reintenta automáticamente.
