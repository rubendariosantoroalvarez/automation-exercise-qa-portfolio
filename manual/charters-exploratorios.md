# Sesiones exploratorias y diseño basado en riesgo

Los siguientes charters guían futuras sesiones acotadas (5–12 minutos cada una). Un charter no cuenta como caso ejecutado adicional. No se declaran realizadas sesiones completas. La primera observación guiada sí está registrada en [evidencias](evidencias/observacion-2026-12-23.md).

| ID | Misión | Riesgo / datos | Oráculo y registro |
|---|---|---|---|
| EX-01 | Navegación con intersticial y regreso por historial | Publicidad inesperada; ruta perdida | M-004–006. Registrar URL, control visible y resultado después de cerrar. |
| EX-02 | Búsqueda flexible | Fragmento inexistente, longitud 0/1, espacios y mayúsculas | M-034–041. No inventar reglas de normalización; documentar comportamiento, no mandar términos masivos ni payloads invasivos. |
| EX-03 | Límites de cantidad | Cero, uno, negativo, decimal | M-053–056. Usar control normal, sin manipular DOM ni saltar validaciones. No presentar orden. |
| EX-04 | Regresión de carrito e identidad | Añadir, borrar, cambio de sesión | M-057–063. Fixture propia y datos ficticios; no tocar terceros. |
| EX-05 | Revisión de orden | Dirección, unidades y subtotal | M-066–073. Detener antes de presentar orden; validar sólo valores propios. |
| EX-06 | Operabilidad básica | Teclado, foco, móvil, texto e imagen | M-079–086. Observar barreras; no afirmar certificación WCAG. |

### Hoja de notas por sesión

- Fecha y horario real inicio/fin (UTC), versión del navegador y viewport.
- Charter y misión; configuración y precondiciones.
- Acciones efectuadas, preguntas que surgieron y oráculos usados.
- IDs efectivamente verificados, esperado vs observado, evidencia.
- Defectos confirmados (si los hay), hipótesis que requieren criterio externo, impedimentos.
- Cobertura pendiente; próxima acción y condición de parada.

### Regla de parada

Una navegación por vez; sin pruebas de carga ni repetición de operaciones fallidas sin entender causa. Ante rate-limit, desafío de acceso, error persistente o limpieza no confirmada, detener el bloque y documentar. Para seguridad, formularios externos son sólo observación visual. No se efectúan pagos ni se introducen datos reales.
