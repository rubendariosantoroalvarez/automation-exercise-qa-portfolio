# Automation Exercise | QA Portfolio


[English version](README.en.md) · [Caso de estudio UI051](docs/recruiter-case-study.md) · [Informe consolidado](docs/informe-consolidado-final.md) · [Seguridad](docs/security-review-professional.md) · [Ejemplos de código](docs/code-examples.md) · [Plan manual](docs/manual-plan.md) · [Código UI](tests/ui/) · [API](tests/api/) · [SQL](tests/db/)

Proyecto educativo de testing de una tienda de práctica, desarrollado con asistencia de IA. Demuestra diseño de casos, automatización, análisis de fallos y trazabilidad; no representa experiencia comercial ni certificación del sitio.

## Resultados documentados — 23/12/2026

| Área | Aprobados | Fallidos | Bloqueados | Sin ejecutar |
|---|---:|---:|---:|---:|
| Selenium / Pytest | 57/66 | 4 | 2 | 3 |
| API REST | 25/25 | 0 | 0 | 0 |
| SQLite local | 27/27 | 0 | 0 | 0 |
| QA manual (observación guiada) | 43/86 | 0 | 2 | 41 |

Framework offline histórico: 502/502; arnés API offline 30/30 en ejecuciones separadas. Integración profesional local completa: 559/559 PASS, 91 live no seleccionadas; [antes/después](evidence/professional-integration/README.md). API real: evidencia acumulada de tres versiones. Postman: colección preparada, no ejecutada en su runtime. CI hospedado: no ejecutado; workflow únicamente manual y offline.

**Selenium:** los cuatro fallos conservados son UI019, UI021, UI025 y UI026 (etiquetas visibles distintas); UI057 y UI064 bloqueados con limpieza real confirmada; UI058, UI065 y UI066 no ejecutados por precondiciones no demostradas. No se confirmó defecto funcional del producto. Ver [matriz UI](docs/ui-traceability.csv) y [cierre final](evidence/windows-final-qa-closure/README.md).

## Tecnologías y arquitectura

Python 3.12 · Selenium · Pytest · Page Object Model · Requests · Postman · SQLite · Git · GitHub Actions · reportes estilo Jira.

- `pages/` y `tests/ui/`: navegación, catálogo, autenticación y carrito.
- `api/`, `tests/api/`, `postman/`: contratos REST y colección.
- `db/`, `tests/db/`: consultas, integridad y transacciones en laboratorio local.
- `manual/`: diseño y trazabilidad de casos.
- `.github/workflows/`: integración continua configurada.

## Caso destacado: UI051

Se investigó una diferencia de espacios en el nombre del mismo producto. ID, precio, cantidad e importe coincidían. Se acotó el criterio textual sin eliminar información y se conservó el fallo original. La revalidación aprobó, pero la diferencia no reapareció; no se afirma que se reparó el sitio.

## Reproducción local

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/Python 3.12 (entorno local registrado):
python -m pip install -r requirements-lock-py312-linux.txt
# Otros sistemas: python -m pip install -r requirements.txt
python -m pip check
python -c "import os, pathlib, subprocess, sys; pathlib.Path('collection-local.txt').write_bytes(subprocess.check_output([sys.executable, '-m', 'pytest', '--collect-only', '-q'], env=dict(os.environ, PYTHONUTF8='1')))"
python scripts/verify_project.py --current-collection collection-local.txt
python -m pytest -m "not live" -q
```

El alcance final permite sólo pruebas offline por defecto; los grupos de continuación stateful y --allow-write están retirados. No activar ninguna regresión remota ni GitHub Actions sin autorización expresa. Las versiones históricas quedan en respaldo privado. CI se configura sólo para dispatch manual con contents:read; nunca se ejecutó en GitHub. Los resultados locales no certifican la aplicación remota.


