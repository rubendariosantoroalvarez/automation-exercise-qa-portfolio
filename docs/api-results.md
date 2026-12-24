# Informe de primera ejecución API — 23/12/2026

## Estado real

| Fase | Diseñados / recolectados | Ejecutados | Aprobados | Fallos Pytest | Omitidos / pendientes |
|---|---:|---:|---:|---:|---:|
| Contrato público HTTP | 18 | 1 | 0 | 1 (ReadTimeout, infraestructura) | 17 omitidos por circuito |
| Flujo cuenta propia | 7 | 0 | 0 | 0 | 7 pendientes (lectura saludable primero) |
| Arnés local, primer lote | 13 | 13 | 13 | 0 | 0 |
| Arnés local, protecciones adicionales | 4 | 4 | 4 | 0 | 0 (13 pruebas anteriores deseleccionadas) |

Los 25 casos de contrato HTTP se recolectaron sin error; no constituyen 25 aprobados. Se efectuó una única solicitud al endpoint GET /api/productsList. La ejecución registró ReadTimeout sin obtener código HTTP ni cuerpo responseCode; el circuito evitó otras 17 solicitudes del lote. No hubo escrituras, altas de usuario, compras ni datos reales.

Pytest público: exit 1, 1 failed, 17 skipped, duración 8.08 s. El fallo se clasifica como bloqueo de acceso/infraestructura indeterminado, no defecto confirmado de la API. Un chequeo independiente por herramienta de consulta web del endpoint devolvió contenido de productos con responseCode 200, pero puede ser caché o rastreo y no valida disponibilidad desde este ejecutor ni representa una ejecución Requests. No se afirma caída general.

Diagnóstico local sin tráfico posterior: Requests 2.32.5 detecta ruta HTTPS mediante proxy y un CA override; no se inspeccionaron valores, hosts, certificados ni credenciales. No existe evidencia causal para atribuir el problema al proxy ni se intenta eludirlo.

Arnés offline: 13/13 (0.06 s) y 4/4 nuevas protecciones de acceso, redacción y respuesta inválida (0.06 s), sin red. Se utilizaron stubs explícitos de Requests. Estos resultados son del cliente de pruebas, no del sitio externo.

Postman: JSON de colección validado y conteo de 27 peticiones; no se ejecutó colección Postman/Newman.

## Evidencias publicables

- api-public-junit.xml y api-public-run-2026-12-23.txt conservan los resultados exactos del fallo/omisión.
- api-offline-junit.xml, api-offline-run-2026-12-23.txt: primer lote local.
- api-offline-privacy-junit.xml, api-offline-privacy-run.txt: cuatro nuevos casos locales.
- Se eliminaron exclusivamente rutas absolutas del workspace y hostname del ejecutor de las copias publicables. Los originales y hashes se conservaron localmente, fuera del repositorio publicable. No se modificaron códigos de salida, duración, pruebas, fallos ni omisiones.

## Reanudación controlada

No reintentar automáticamente. Sólo tras un cambio material verificable (por ejemplo, acceso autorizado a la red desde un entorno saludable), ejecutar manualmente un único caso:

    python -m pytest --live --max-live-cases=1 -q -s tests/api/test_public_contract.py::test_api_001_products_catalog

El timeout de conexión/lectura es 8/15 s; no modificar configuración del proxy ni TLS para sortear restricciones. Si este caso no obtiene respuesta válida, detener. Si es exitoso, ejecutar los 17 restantes por selección explícita sin repetir el caso aprobado. Mantener máximo 30 solicitudes por sesión y mínimo 2 s entre inicios. Sólo después de salud confirmada considerar los siete casos opt-in con una identidad sintética propia y limpieza, en una nueva ventana sin otro tráfico real. No usar opciones de pytest que expongan variables locales ni publicar credenciales sintéticas.

Las protecciones del cliente (restricción de dominio/rutas/métodos, HTTP/JSON, no redirección, presupuesto, circuito por 401/403/429/5xx/timeout/JSON inválido y redacción) se verifican localmente.
