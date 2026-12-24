"""Create private local disposable Postman fixture; not a network request."""
from pathlib import Path
import sys
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from support.recovery import RecoveryRecord,RecoveryUnavailable
from support.stateful_global import require_global_stateful_clearance,GlobalStatefulHold

nonce=uuid4().hex
try:
    require_global_stateful_clearance()
    Path("reports").mkdir(exist_ok=True)
    record=RecoveryRecord.prepare(f"qa-pm-{nonce}@example.invalid",f"QAf-{nonce}!",nonce=nonce)
except (RecoveryUnavailable,GlobalStatefulHold,OSError):
    raise SystemExit("Private recovery record unavailable; Postman write flow remains disabled")
print("Private generated fixture stored in reports/private-recovery/. Read it locally only; never export credentials or logs.")
