# Selenium — revalidación Windows V2 de la clasificación

**23/12/2026 UTC.** Se ejecutó exclusivamente UI-001 en perfil aislado con Chrome y ChromeDriver compatibles. Resultado **1 skipped (BLOQUEADO)**, 21,03 s de Pytest, exit 0 exclusivamente por omisión; **0 aprobados, 0 fallados en V2**. Mensaje exacto: CONSENT_BLOCKED: known privacy prompt; no consent action taken.

El propósito de este intento fue comprobar la clasificación ante los controles de privacidad observados en V1, no conceder consentimiento ni repetir todos los escenarios. El driver finalizó normalmente (exit0), no quedaron procesos del perfil y no se realizó ninguna acción de consentimiento, compra o navegación UI posterior. No se verificó la parte funcional de nombres destacados.

El fallo de UI-001 en V1 (0 nombres visibles), registrado en [evidencia V1](../evidence/windows-v1/ui-smoke-console.txt), queda intacto. V2 clasifica el obstáculo observado y no equivale a aprobación del caso funcional. Los otros 65 casos de Selenium no se ejecutaron. No se desactivaron mecanismos de privacidad; sólo se podría continuar si existiera una decisión inequívoca y autorizada mediante controles normales, sin aceptar datos ni publicidad innecesarios.

Evidencia: [consola V2](../evidence/windows-v2/ui-cmp-classifier-console.txt), [JUnit](../evidence/windows-v2/ui-cmp-classifier-result.xml), [contexto](../evidence/windows-v2/README.md) y [trazabilidad](ui-traceability.csv).
