"""Private, ignored records for disposable accounts that may need later cleanup."""
import json
import os
from pathlib import Path
import re
import stat
from uuid import uuid4

from support.settings import BASE_URL

RECOVERY_DIR = Path("reports/private-recovery")
EMAIL_RE = re.compile(r"(?:qa-portfolio-[a-f0-9]{32}@example[.](?:com|invalid)|qa-(?:fixture|pm)-[a-f0-9]{32}@example[.]invalid)")
PASS_RE = re.compile(r"(?:Qa-[a-f0-9]{28}|QAf-[a-f0-9]{32}!)")


class RecoveryUnavailable(RuntimeError):
    """No mutation is permitted without a private recovery record."""


class RecoveryRecord:
    def __init__(self,path,windows_identity=None):
        self._path=path
        self._windows_identity=windows_identity

    def __repr__(self):
        return "<PrivateSyntheticRecoveryRecord>"

    @classmethod
    def prepare(cls, email, password, *, root=RECOVERY_DIR, nonce=None):
        if not (EMAIL_RE.fullmatch(email) and PASS_RE.fullmatch(password)):
            raise RecoveryUnavailable("Not a generated synthetic identity")
        root=Path(root)
        ident=uuid4().hex
        path=root/(ident+".json")
        payload={"target":BASE_URL,"email":email,"password":password,"state":"pending_or_uncertain"}
        if nonce is not None:
            if not re.fullmatch(r"[a-f0-9]{32}",nonce) or email!=f"qa-pm-{nonce}@example.invalid" or password!=f"QAf-{nonce}!":
                raise RecoveryUnavailable("Invalid Postman synthetic fixture")
            payload["fixture_nonce"]=nonce
        if os.name=="nt":
            from support.windows_recovery import windows_store,WindowsAclUnavailable
            try:
                identity=windows_store().write_record(root,path.name,json.dumps(payload).encode("utf-8"))
            except WindowsAclUnavailable as error:
                raise RecoveryUnavailable(str(error)+"; mutation withheld") from None
            except OSError:
                raise RecoveryUnavailable("Private Windows recovery unavailable; mutation withheld") from None
            return cls(path,identity)
        if os.name!="posix":
            raise RecoveryUnavailable("Private recovery permissions not verified on this OS")
        root.mkdir(parents=True,exist_ok=True,mode=0o700)
        st=root.stat()
        if root.is_symlink() or st.st_uid!=os.getuid() or stat.S_IMODE(st.st_mode)!=0o700:
            raise RecoveryUnavailable("Private recovery folder not owner-only")
        flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL
        if hasattr(os,"O_NOFOLLOW"):
            flags|=os.O_NOFOLLOW
        fd=os.open(path,flags,0o600)
        try:
            if stat.S_IMODE(os.fstat(fd).st_mode)!=0o600:
                raise RecoveryUnavailable("Private recovery file not owner-only")
            with os.fdopen(fd,"w",encoding="utf-8",closefd=False) as stream:
                json.dump(payload,stream)
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            os.close(fd)
        return cls(path)

    def confirm_cleaned(self):
        """Caller must already have verified that the owned login no longer exists."""
        if self._windows_identity is not None:
            from support.windows_recovery import windows_store,WindowsAclUnavailable
            try:
                windows_store().retire_record(self._path.parent,self._path.name,self._windows_identity)
            except WindowsAclUnavailable as error:
                raise RecoveryUnavailable(str(error)+"; retirement not confirmed") from None
            except OSError:
                raise RecoveryUnavailable("Windows recovery retirement not confirmed") from None
        else:
            self._path.unlink()
