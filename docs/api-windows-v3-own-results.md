# API de cuenta sintética propia — ciclo Windows V3

**23/12/2026 UTC.** Una única cuenta desechable del laboratorio, una sola ejecución serial de API-019–025. La copia Windows se construyó a partir del checkpoint V2 verificado y los cinco archivos del candidato nativo V3 verificados. Previamente, prueba nativa de ACL local 6/6 real, sin tráfico; al ejecutar la cuenta se activó opt-in explícito sólo en el proceso aislado. No se utilizaron datos personales ni cuentas ajenas.

**Resultado: 7/7 pruebas aprobadas, 0 fallos/errores/omitidas; 9 solicitudes HTTP200.** Pytest/JUnit 17,108 s, duración de proceso 18,649 s. No reintentos. La respuesta funcional se valida además del código HTTP.

| Caso | Operación | HTTP / negocio | Duración de solicitud |
|---|---|---|---:|
| API-019 | Alta única, fixture propia | 200 / 201 | 2343 ms |
| API-020 | Verificación login propio correcto | 200 / 200 | 541 ms |
| API-021 | Contraseña incorrecta de cuenta propia | 200 / 404 | 464 ms |
| API-022 | Detalle de cuenta propia e identidad coincidente | 200 / 200 | 672 ms |
| API-023 | Repetición de alta con el mismo identificador propio | 200 / 400 | 844 ms |
| API-024 | Actualización y posterior lectura de campos propios | 200 / 200; 200 / 200 | 827; 807 ms |
| API-025 | Borrado y posterior verificación de login inexistente | 200 / 200; 200 / 404 | 579; 669 ms |

Se comprobó retiro del registro privado nativo sólo tras respuesta de borrado y login404 posterior; cero entradas restantes. El proceso de restauración del opt-in ejecutó finally. El primer control del entorno del shell padre no fue afirmativo (distinción null/vacío); un proceso independiente fresco comprobó opt-in de proceso deshabilitado/no configurado, y también usuario y máquina deshabilitados. No se cambió una configuración global. No se conserva el contenido del registro ni el identificador de cuenta. El resultado demuestra el ciclo de una sola cuenta sintética y no ofrece garantía universal de persistencia del servicio.

**Cobertura de contrato vigente API: 25/25 casos únicos aprobados a través de tres versiones** (15 V1 sin cambio, tres V2 revalidados, siete V3 propios). No se trata de un único run íntegro de 25 en V3; los dos fallos V1 de hipótesis lexical no desaparecen. Postman conserva una colección compatible, pero su ejecución real permanece pendiente.

Evidencia exacta saneada y revisada: [README de ejecución](../evidence/windows-api-own-v3/README.md), [consola](../evidence/windows-api-own-v3/console-sanitized.txt), [JUnit](../evidence/windows-api-own-v3/result.xml), [matriz consolidada](api-execution-matrix.csv), [prueba ACL nativa](windows-private-acl.md). No se incluye cuerpo de respuestas, credenciales, cookies, perfiles ni logs privados.
