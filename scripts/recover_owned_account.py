"""Explicit, serial cleanup of one retained synthetic fixture after verified recovery."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from api.client import ApiClient,ApiUnavailable,assert_contract
from support.recovery import RECOVERY_DIR,EMAIL_RE,PASS_RE
from support.settings import BASE_URL

def confirm_absence(client,credentials,login=None):
    """Both documented endpoints must prove absence, not merely failed login."""
    if login is None:
        login=client.call("POST","/api/verifyLogin",data=credentials,cleanup=True)
    assert_contract(login,404)
    detail=client.call("GET","/api/getUserDetailByEmail",params={"email":credentials["email"]},cleanup=True)
    assert_contract(detail,404)
    if detail.payload.get("user"):
        raise AssertionError("Own account detail unexpectedly remains")


def recover_one(client,credentials,retire):
    """Maximum five serial requests, exact synthetic identity, one delete at most."""
    verify=client.call("POST","/api/verifyLogin",data=credentials)
    if verify.code==404:
        confirm_absence(client,credentials,login=verify)
        retire()
        print("Owned synthetic login404 and detail404 confirmed; private record retired.")
        return
    assert_contract(verify,200)
    if "exists" not in str(verify.payload.get("message","")).casefold():
        raise AssertionError("Recovery ownership not verified")
    detail=client.call("GET","/api/getUserDetailByEmail",params={"email":credentials["email"]})
    assert_contract(detail,200)
    user=detail.payload.get("user")
    if not isinstance(user,dict) or user.get("email")!=credentials["email"]:
        raise AssertionError("Recovery ownership detail mismatch; values withheld")
    deleted=client.call("DELETE","/api/deleteAccount",data=credentials,cleanup=True)
    assert_contract(deleted,200)
    confirm_absence(client,credentials)
    retire()
    print("Own synthetic deletion and login404/detail404 confirmed; private record retired.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record",help="Basename of one private recovery JSON record")
    parser.add_argument("--confirm-practice-account", action="store_true",required=True,
                        help="Use only after an authorized healthy read-only check")
    args=parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{32}[.]json",args.record):
        raise SystemExit("Recovery withheld: invalid record basename")
    root=RECOVERY_DIR
    path=root/args.record
    windows_identity=None
    store=None
    if os.name=="nt":
        from support.windows_recovery import windows_store,WindowsAclUnavailable
        try:
            store=windows_store()
            raw,windows_identity=store.read_record(root,args.record)
        except (WindowsAclUnavailable,OSError):
            raise SystemExit("Recovery withheld: Windows private ACL/identity not verified") from None
    elif os.name=="posix":
        if root.is_symlink() or path.is_symlink() or not path.is_file():
            raise SystemExit("Recovery withheld: invalid record")
        for p,mode in ((root,0o700),(path,0o600)):
            st=p.stat()
            if st.st_uid!=os.getuid() or stat.S_IMODE(st.st_mode)!=mode:
                raise SystemExit("Recovery withheld: private permissions not verified")
        raw=path.read_bytes()
    else:
        raise SystemExit("Recovery withheld: unsupported private permissions")
    try:
        data=json.loads(raw)
        email,password=data["email"],data["password"]
        if data.get("target")!=BASE_URL or not EMAIL_RE.fullmatch(email) or not PASS_RE.fullmatch(password):
            raise ValueError()
    except (ValueError,TypeError,KeyError):
        raise SystemExit("Recovery withheld: invalid synthetic identity")
    def retire():
        if store is not None:
            try:
                store.retire_record(root,args.record,windows_identity)
            except Exception:
                raise SystemExit("Recovery record retirement not confirmed; preserve private record") from None
        else:
            path.unlink()
    credentials={"email":email,"password":password}
    client=ApiClient()
    try:
        recover_one(client,credentials,retire)
    except (ApiUnavailable,AssertionError):
        raise SystemExit("Availability/contract blocked; private record retained, no automatic retry") from None
    finally:
        client.close()

if __name__=="__main__":
    main()
