"""One local-only V40 UI062 pre-effect record retirement; never contacts the site.

The recovery record uses the generic pending_or_uncertain state. It is not
evidence of an inert operation; only the separately reviewed exact V40 failure,
source hashes and external sole-record/process/profile metadata authorize this
one retirement. No profile contents are read or deleted here.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

SOURCE_SHA={
 "support/owned_ui.py":"6ff260872c17b1a03c385a8330fcf42d61d9fdc442656e92fad00e466ab9e184",
 "tests/ui/conftest.py":"75075b37995e37b7d33baa607bc59d0612e7521a9bd2d87ac0f9969467a1ee80",
 "support/recovery.py":"41607d58038fc7a848655d83c146d6000cc4a9751fb6d654c9372138fa3a0f5d",
}
PROOF_ZIP_SHA="8e35aa3bc77f9a6b1b1ee968c715b1b595dd956195d634399d77580b4cd30a7f"
PROOF_MEMBERS={
 "ui060-063-junit-sanitized.xml":"69c58cdd3e05da3cb5b41f79a9d3cac564bbc61046d11bca05d415efcaf0c5cb",
 "console-sanitized.log":"69dfba92ee6160542553ac916034df9e1c70cb002e6ff41ced483365b41343d3",
 "confirmed-api-sequences.json":"72cb9d40f75bcb605836ec5097eed2bd1174a852fb7e58f969fbd0248a89e33d",
}
ATTESTATION="UI062_V40_PRE_EFFECT_FAILURE_SOLE_RECORD_NORMAL_QUIT_ZERO_PROCESSES"

class InertHold(RuntimeError):pass

_STAGE="initial"

def stage(name,state):
    """Fixed diagnostic categories only; no paths, values, or record identifiers."""
    global _STAGE
    require(name in {"os","attestation","cwd","source","proof-zip","proof-members","sole-record","native-store","native-read","schema","native-retire","verify-zero"})
    require(state in {"before","after"})
    _STAGE=name+":"+state
    print("INERT_UI062_STAGE: "+_STAGE,flush=True)

def report_failure(error):
    category=type(error).__name__
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,62}",category):
        category="UnknownException"
    print("INERT_UI062_STAGE_FAILURE: "+_STAGE+" type="+category,flush=True)

def require(condition):
    if not condition:raise InertHold("INERT_UI062_HOLD: exact local proof not confirmed; preserve record/profile")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_record(raw):
    # All checks local; never return, print, or archive a value from the record.
    try:
        payload=json.loads(raw)
        require(type(payload) is dict and set(payload)=={"target","email","password","state"})
        require(payload["target"]=="https://automationexercise.com")
        require(payload["state"]=="pending_or_uncertain")
        require(isinstance(payload["email"],str) and re.fullmatch(r"qa-portfolio-[a-f0-9]{32}@example[.]invalid",payload["email"]) is not None)
        require(isinstance(payload["password"],str) and re.fullmatch(r"Qa-[a-f0-9]{28}",payload["password"]) is not None)
    except (ValueError,TypeError,KeyError):raise InertHold("INERT_UI062_HOLD: private record schema not confirmed") from None

def verify_proof(evidence):
    stage("proof-zip","before")
    require(evidence.is_file() and not evidence.is_symlink() and digest(evidence)==PROOF_ZIP_SHA)
    stage("proof-zip","after")
    stage("proof-members","before")
    with zipfile.ZipFile(evidence) as archive:
        require(len(archive.namelist())==len(PROOF_MEMBERS) and set(archive.namelist())==set(PROOF_MEMBERS))
        require(all(hashlib.sha256(archive.read(name)).hexdigest()==sha for name,sha in PROOF_MEMBERS.items()))
    stage("proof-members","after")

def exact_scope(project,basename,evidence,attest):
    stage("attestation","before")
    require(attest==ATTESTATION and re.fullmatch(r"[a-f0-9]{32}[.]json",basename) is not None)
    stage("attestation","after")
    stage("cwd","before")
    require(project==Path.cwd().resolve(strict=True)==Path(__file__).resolve().parents[1])
    require(project.name=="automation-exercise-qa-portfolio" and not project.is_symlink())
    stage("cwd","after")
    stage("source","before")
    require(all(digest(project/p)==sha for p,sha in SOURCE_SHA.items()))
    stage("source","after")
    verify_proof(evidence)
    stage("sole-record","before")
    recovery=project/"reports/private-recovery"
    require(recovery.is_dir() and not recovery.is_symlink() and sorted(p.name for p in recovery.iterdir())==[basename])
    stage("sole-record","after")
    return recovery

def retire_local_record(store,recovery,basename):
    stage("native-read","before")
    raw,identity=store.read_record(recovery,basename)
    stage("native-read","after")
    stage("schema","before")
    try:validate_record(raw)
    finally:del raw
    stage("schema","after")
    # Native handle retirement verifies same volume/file-index/content digest
    # and protected owner-only ACL; the helper never deletes by path.
    stage("native-retire","before")
    store.retire_record(recovery,basename,identity)
    stage("native-retire","after")
    stage("verify-zero","before")
    require(not (recovery/basename).exists() and not any(recovery.iterdir()))
    stage("verify-zero","after")
    print("INERT_UI062: exact pre-effect private record retired via native ACL identity; no site/API/browser action")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",required=True)
    parser.add_argument("--reviewed-evidence",type=Path,required=True)
    parser.add_argument("--attest",required=True)
    args=parser.parse_args()
    stage("os","before")
    require(os.name=="nt")
    stage("os","after")
    project=Path.cwd().resolve(strict=True)
    recovery=exact_scope(project,args.record,args.reviewed_evidence,args.attest)
    stage("native-store","before")
    from support.windows_recovery import windows_store
    store=windows_store()
    stage("native-store","after")
    retire_local_record(store,recovery,args.record)
    print("INERT_UI062_VERIFIED_LOCAL_RECORD_ZERO: external runner may retire ONLY original exact profile after independent process/owner/metadata recheck")

if __name__=="__main__":
    try:main()
    except Exception as error:
        report_failure(error)
        raise SystemExit("INERT_UI062_HOLD: local retirement not confirmed; preserve original profile and any remaining record") from None
