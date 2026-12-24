# Laboratorio SQLite (offline)

Modelo sintético de comercio electrónico, separado del sistema Automation Exercise. No replica sus datos ni pretende probar su base interna. Moneda representada en centavos enteros para evitar errores de redondeo con coma flotante.

| Requisito | Ejercicio / evidencia |
|---|---|
| SELECT | inventario agotado |
| JOIN | líneas del carrito con catálogo y cliente |
| GROUP BY | ventas completadas por categoría, otros estados excluidos |
| INSERT | nueva línea de carrito |
| UPDATE | cambiar cantidad y stock |
| DELETE | borrar línea; cascada controlada en órdenes |
| Integridad | FK, unicidad, CHECK, límites 1–99, valores inválidos, precio/stock no negativos |
| Consistencia transaccional | checkout simulado, precios históricos, rollback total ante stock insuficiente y fallo SQL |
| Aislamiento | conexión en memoria por prueba, prohibir sobrescritura de archivo existente |

Ejecutar desde raíz:

    python -m pytest -q tests/db

El archivo db/queries.sql contiene ejemplos SQL reproducibles; db/schema.sql y db/seed.sql son datos sintéticos.

Resultado real inicial (23/12/2026): 27 pruebas ejecutadas, 27 aprobadas, 0 falladas, 0 bloqueadas. Duración Pytest: 0.34 segundos. Consulte sql-execution-2026-12-23.txt y sql-execution-source-sha256.txt. No se validó ninguna base externa.

Después del resultado inicial se incorporó exclusivamente el marcador pytest db al módulo de pruebas para permitir selección por fase. Las aserciones y código del laboratorio no cambiaron. El hash del módulo en sql-execution-source-sha256.txt corresponde al momento de ejecución; la nueva revisión se incluye en el manifiesto final de fuentes.
