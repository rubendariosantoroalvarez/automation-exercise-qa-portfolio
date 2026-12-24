"""Isolated Windows native ACL probe; only synthetic local files, no network."""
import argparse
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from support.accounts import Account
from support.recovery import RecoveryRecord,RecoveryUnavailable
from support.windows_recovery import windows_store,WindowsAclUnavailable

def require(condition,name):
    if not condition: raise RuntimeError(name)
    print("PASS "+name,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-local-only",action="store_true",required=True)
    parser.parse_args()
    if os.name!="nt":
        raise SystemExit("Native Windows probe requires Windows")
    project=Path(__file__).resolve().parents[1]
    if Path.cwd().resolve()!=project:
        raise SystemExit("Run inside the independent QA project root")
    reports=project/"reports"
    reports.mkdir(exist_ok=True)
    # A unique test directory and a separate intentionally unprotected empty
    # negative directory; no existing ACL is changed.
    root=reports/("windows-acl-probe-"+uuid4().hex)
    negative=reports/("windows-acl-negative-"+uuid4().hex)
    fixture=Account.fresh()
    previous=os.environ.pop("AE_WINDOWS_RECOVERY_OPT_IN",None)
    try:
        try:
            RecoveryRecord.prepare(**fixture.login_fields(),root=root)
        except RecoveryUnavailable:
            require(not root.exists(),"opt-in-denied-before-create")
        else: raise RuntimeError("opt-in did not block")
        os.environ["AE_WINDOWS_RECOVERY_OPT_IN"]="1"
        record=RecoveryRecord.prepare(**fixture.login_fields(),root=root)
        store=windows_store()
        raw,identity=store.read_record(root,record._path.name)
        payload=json.loads(raw)
        require(payload["email"]==fixture.email and payload["password"]==fixture.password and identity==record._windows_identity,
                "atomic-dir-file-owner-DACL-readback")
        # A mismatched digest cannot retire even a correctly ACL-protected file.
        from support.windows_recovery import RecordIdentity
        wrong=RecordIdentity(identity.volume,identity.index,"0"*64)
        try:
            store.retire_record(root,record._path.name,wrong)
        except WindowsAclUnavailable:
            require(record._path.is_file(),"retirement-mismatch-retained")
        else: raise RuntimeError("wrong identity accepted")
        record.confirm_cleaned()
        require(not record._path.exists(),"verified-handle-retired")
        negative.mkdir()
        try:
            RecoveryRecord.prepare(**fixture.login_fields(),root=negative)
        except RecoveryUnavailable:
            require(not list(negative.iterdir()),"default-DACL-directory-rejected-no-write")
        else: raise RuntimeError("default directory accepted")
        # Default/inherited file with inert marker only; no credential payload.
        dummy=root/(uuid4().hex+".json")
        dummy.write_bytes(b"inert local ACL negative probe")
        try:
            store.read_record(root,dummy.name)
        except WindowsAclUnavailable:
            require(dummy.is_file(),"default-DACL-file-read-rejected")
        else: raise RuntimeError("default file accepted")
        dummy.unlink()
        negative.rmdir()
        root.rmdir()
        print("WINDOWS_NATIVE_ACL_LOCAL_PROOF_6_OF_6; NO_NETWORK",flush=True)
    finally:
        if previous is None:
            os.environ.pop("AE_WINDOWS_RECOVERY_OPT_IN",None)
        else:
            os.environ["AE_WINDOWS_RECOVERY_OPT_IN"]=previous

if __name__=="__main__":
    main()
