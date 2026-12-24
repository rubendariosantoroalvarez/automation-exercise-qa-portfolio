# Automation Exercise | QA Portfolio


[Español](README.md) · [Case study](docs/recruiter-case-study.md) · [Full report (ES)](docs/informe-consolidado-final.md) · [Security review (ES)](docs/security-review-professional.md) · [Code examples](docs/code-examples.md) · [UI tests](tests/ui/) · [API tests](tests/api/) · [SQL tests](tests/db/)

AI-assisted educational testing project for a practice e-commerce website. It demonstrates test design, automation, failure investigation and traceability, not commercial work experience or product certification.

## Documented results — December 23, 2026

| Area | Passed | Failed | Blocked | Not run |
|---|---:|---:|---:|---:|
| Selenium / Pytest | 57/66 | 4 | 2 | 3 |
| REST API | 25/25 | 0 | 0 | 0 |
| Local SQLite | 27/27 | 0 | 0 | 0 |
| Manual QA (guided observation) | 43/86 | 0 | 2 | 41 |

Historical offline framework: 502/502; offline API harness: 30/30, separate runs. Professional integration local full offline suite: 559/559 PASS, 91 live deselected; [before/after](evidence/professional-integration/README.md). Live API evidence accumulated across three versions. Postman collection prepared but not run in Postman. Hosted CI has not run. Workflow is offline-only and manually dispatched.

**Selenium:** four preserved failures UI019, UI021, UI025, UI026 (visible label discrepancies); UI057 and UI064 blocked with verified cleanup; UI058, UI065, UI066 not run due to unverified prerequisites. No functional product defect confirmed. See [UI matrix](docs/ui-traceability.csv) and [final closure](evidence/windows-final-qa-closure/README.md).

## Stack and structure

Python 3.12, Selenium, Pytest, Page Object Model, Requests, Postman, SQLite, Git, GitHub Actions and Jira-style issue reports.

- `pages/`, `tests/ui/`: browser automation.
- `api/`, `tests/api/`, `postman/`: REST contracts.
- `db/`, `tests/db/`: synthetic local SQL lab.
- `manual/`: test design and traceability.
- `.github/workflows/`: CI configuration.

## Featured investigation: UI051

A whitespace difference in a product name caused a comparison failure while identity, unit price, quantity and total matched. The assertion was narrowly refined, preserving the original failure. A subsequent run passed without reproducing the discrepancy; no application fix is claimed.

## Local reproduction

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/Python 3.12 (recorded local environment):
python -m pip install -r requirements-lock-py312-linux.txt
# Other systems: python -m pip install -r requirements.txt
python -m pip check
python -c "import os, pathlib, subprocess, sys; pathlib.Path('collection-local.txt').write_bytes(subprocess.check_output([sys.executable, '-m', 'pytest', '--collect-only', '-q'], env=dict(os.environ, PYTHONUTF8='1')))"
python scripts/verify_project.py --current-collection collection-local.txt
python -m pytest -m "not live" -q
```

Final scope defaults to offline; live stateful continuation and --allow-write are retired. Do not start remote regression or GitHub Actions without express authorization. Original history is privately backed up. CI is manual dispatch only, contents:read, never hosted-run. Local checks do not certify the remote application.

