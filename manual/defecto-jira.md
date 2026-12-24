# Plantilla de reporte de incidencia — compatible con registro manual en Jira

**Estado real del proyecto:** no hay defectos confirmados en el recorrido observado. Esta plantilla no representa un ticket creado en Jira ni se enviará al proveedor.

## Campos

| Campo | Qué consignar |
|---|---|
| Summary | [Área] Acción concreta + síntoma |
| Issue Type | Bug sólo si hay defecto confirmado; Task/Observation para hipótesis, entorno o investigación |
| Description | Qué función se estaba probando y por qué importa |
| Environment | Navegador y versión, SO, viewport, fecha UTC, ambiente, sesión y ruta; no credenciales |
| Test case / Requirement | IDs M-xxx, R-xxx; referencia del oráculo Dxx o propuesta P |
| Preconditions | Fixture propia, condiciones previas y configuración |
| Steps to reproduce | Pasos numerados, datos no sensibles, frecuencia y punto exacto |
| Expected result | Oráculo y fuente; no describir como requisito confirmado una hipótesis |
| Actual result | Evidencia verificable, hora y comportamiento exacto |
| Reproducibility | N intentos / M reproducidos, sólo si se ejecutaron; limitar intentos |
| Severity | Impacto técnico/funcional |
| Priority | Urgencia de corrección |
| Attachments | Captura/log real revisado, ruta local o evidencia; nunca contraseñas/PII |
| Labels | manual, regression, checkout, etc. |
| Status | Open / In Progress / Fixed / Retest / Closed / Blocked; adaptar al flujo del equipo |

### Criterio de severidad y prioridad

| Severidad | Ejemplo conceptual (no observado) |
|---|---|
| Crítica | Operación no autorizada, pérdida grave de datos o compra real errónea |
| Alta | Flujo principal de autenticación/carrito/revisión bloqueado |
| Media | Función concreta incorrecta con workaround utilizable |
| Baja | Problema visual o claridad sin impedir tarea |

- P1: resolver antes de una entrega crítica, aunque el defecto de UI no sea de máxima severidad.
- P2: resolver en ciclo próximo.
- P3: mejora no urgente.

La severidad mide impacto; la prioridad mide urgencia negociada. Si el oráculo figura como P (criterio propuesto), confirmar con responsable antes de registrar Bug.

## Registro real observado: OBS-01

- **Summary:** [Navegación] Publicidad intersticial antes de catálogo.
- **Tipo:** Observation / impedimento potencial de entorno, **no Bug confirmado**.
- **Caso:** M-004 (recuperabilidad, APROBADO_OBSERVADO).
- **Entorno:** Chrome remoto, sesión anónima, 23/12/2026 UTC.
- **Pasos:** abrir portada, seleccionar Productos, esperar estado, seleccionar botón de cierre del anuncio cuando aparece.
- **Esperado:** reanudar navegación original después de cerrar.
- **Actual:** intersticial visible en `#google_vignette`; tras cerrar el anuncio se llegó a `/products`.
- **Frecuencia:** una aparición, una resolución observada. No medir recurrencia con una sola ejecución.
- **Evidencia:** [E-02](evidencias/observacion-2026-12-23.md).
- **Impacto:** puede interrumpir interacción automatizada; no impidió navegar en la sesión observada.
- **Disposición:** registrar como riesgo y manejar sólo un control de cierre legítimo; si impide una prueba, anotar bloqueo de entorno y reevaluar.
