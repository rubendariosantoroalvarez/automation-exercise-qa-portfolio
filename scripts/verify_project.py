"""Static integrity checks for the portfolio. No network or test execution."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--current-collection", type=Path, help="Collection-only output to compare with the versioned inventory")
args = parser.parse_args()
def read_csv(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

manual = read_csv("manual/casos.csv")
assert len(manual) == len({row["id"] for row in manual}) == 86
assert Counter(row["estado"] for row in manual) == {"APROBADO_OBSERVADO": 43, "BLOQUEADO":2, "NO_EJECUTADO":41}
trace=read_csv("manual/trazabilidad.csv")
assert {ref.strip() for row in trace for ref in row["casos_manuales"].split(";")} == {row["id"] for row in manual}
ui=read_csv("docs/ui-traceability.csv")
assert len(ui) == len({row["id"] for row in ui}) == 66
assert all(row["pytest_nodeid"].startswith("tests/ui/") for row in ui)
assert Counter(row["estado_v2"] for row in ui)=={"BLOQUEADO_CONSENT_V2":1,"NO_EJECUTADO_V2":65}
assert Counter(row["estado_contrato_actual"] for row in ui)=={"APROBADO_REAL_V6":1,"APROBADO_REAL_V7":6,"APROBADO_REAL_V8_A":5,"APROBADO_REAL_V8_B":2,"APROBADO_REAL_V9_D":2,"APROBADO_REAL_V9C":1,"APROBADO_REAL_V10_E":8,"APROBADO_REAL_V10_DETAILS":1,"APROBADO_REAL_V11_035":1,"APROBADO_REAL_V11_D_PENDING":3,"FALLIDO_REAL_V10_DETAILS":1,"FALLIDO_REAL_V10_C_PENDING":1,"FALLIDO_REAL_V9_NOMBRE_VISIBLE":1,"APROBADO_REAL_V11D_034":1,"APROBADO_REAL_V11D_C_PENDING":5,"FALLIDO_REAL_V9C":1,"APROBADO_REAL_V17_LOGIN_PROBE":1,"APROBADO_REAL_V16_GUEST_QUANTITIES":4,"APROBADO_REAL_V17_LOGIN_VALIDATION":3,"APROBADO_REAL_V17_SIGNUP_VALIDATION":2,"APROBADO_REAL_V36_UI051":1,"APROBADO_REAL_V24_UI053":1,"APROBADO_REAL_V26_UI055":1,"APROBADO_REAL_V29_MODAL_OPS":3,"BLOQUEADO_V32_RECUPERADO_V35":1,"APROBADO_REAL_V38_UI059":1,"APROBADO_REAL_V40_IDENTITY":2,"APROBADO_REAL_V43P_IDENTITY":2,"BLOQUEADO_REAL_V46_OWN_CHECKOUT_LIMPIO":1,"NO_EJECUTADO":3}
assert Counter(row["estado_v7"] for row in ui)=={"APROBADO_REAL_V7":6,"APROBADO_V6_NO_REPETIDO":1,"NO_EJECUTADO_V7":59}
assert Counter(row["estado_v6"] for row in ui)=={"APROBADO_REAL_V6":1,"NO_EJECUTADO_V6":65}
assert Counter(row["estado_v5"] for row in ui)=={"BLOQUEADO_PRE_SITE_V5":1,"NO_EJECUTADO_V5":65}
assert Counter(row["estado_v1"] for row in ui)=={"FALLIDO_V1_CMP_OBSERVADO":1,"NO_EJECUTADO_V1":65}
api=read_csv("docs/api-execution-matrix.csv")
assert len(api)==25 and Counter(row["estado_windows_v1"] for row in api)=={"APROBADO_V1":16,"FALLIDO_HIPOTESIS_LITERAL":2,"NO_EJECUTADO_MUTACION":7}
assert Counter(row["estado_contrato_actual"] for row in api)=={"APROBADO_V1_SIN_CAMBIO":15,"APROBADO_V2":3,"APROBADO_V3_CUENTA_PROPIA":7}
collection=(ROOT/"evidence/integration-collection.txt").read_text().splitlines()
nodes=[line for line in collection if line.startswith("tests/") and "::" in line]
assert len(nodes)==len(set(nodes))==650
if args.current_collection:
    current = [line for line in args.current_collection.read_text().splitlines() if line.startswith("tests/") and "::" in line]
    assert len(current)==len(set(current)) and set(current)==set(nodes), "Current collected nodes differ from the versioned inventory"
counts=Counter(line.split("/")[1] for line in nodes)
assert counts=={"api":55,"db":27,"framework":502,"ui":66}
offline=(ROOT/"evidence/offline-collection.txt").read_text()
assert "559/650 tests collected" in offline or "559 tests collected" in offline
postman=json.loads((ROOT/"postman/automation-exercise.postman_collection.json").read_text())
assert sum(len(folder.get("item",[])) for folder in postman["item"]) == 28
# Validate local Markdown references. Remote links are checked separately at publication.
for path in [*ROOT.glob("README*.md"), *ROOT.glob("docs/*.md")]:
    for link in re.findall(r"\]\(([^ )]+)\)",path.read_text()):
        if "://" in link or link.startswith("#") or link.startswith("mailto:"):
            continue
        target=link.split("#",1)[0]
        if target:
            assert (path.parent/target).exists(),f"Missing local link: {path.name} -> {target}"
print("Static integrity OK: manual 86, UI 66, API 25 + harness 30, DB 27, framework 502, 650 collected, 559 offline selected, Postman 28 future requests.")
