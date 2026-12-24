"""Owner-only Windows recovery storage candidate; no global ACL changes.

Atomic security descriptors are supplied when creating a PRIVATE DIRECTORY
and each new record. Every read/write/retirement uses verified handles. This
module is not proof of Windows ACL behavior until the native tests pass in
the intended Windows QA environment.
"""
from contextlib import contextmanager
import ctypes
from ctypes import wintypes as W
from dataclasses import dataclass
import hashlib
import ntpath
import os
from pathlib import Path
import stat


class WindowsAclUnavailable(RuntimeError):
    """The owner-only ACL could not be established or checked."""


FILE_ALL_ACCESS = 0x001F01FF
DACL_PRESENT = 0x0004
DACL_DEFAULTED = 0x0008
DACL_PROTECTED = 0x1000
ATTR_DIRECTORY = 0x10
ATTR_REPARSE = 0x400
READ_CONTROL = 0x00020000
READ_ATTRIBUTES = 0x80
DELETE = 0x00010000
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_FLAG_OPEN_REPARSE_POINT = 0x00200000
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
OPEN_EXISTING = 3
CREATE_NEW = 1
SHARE_READ = 1
SHARE_WRITE = 2
MAX_RECORD = 8192


@dataclass(frozen=True)
class Ace:
    type: int
    flags: int
    mask: int
    sid: str


@dataclass(frozen=True)
class RecordIdentity:
    volume: int
    index: int
    digest: str


def descriptor_allowed(owner, current_sid, control, aces):
    """Pure fail-closed policy; native calls supply owner/control/ACE evidence."""
    return (
        owner == current_sid and bool(control & DACL_PRESENT)
        and bool(control & DACL_PROTECTED) and not bool(control & DACL_DEFAULTED)
        and tuple(aces) == (Ace(0, 0, FILE_ALL_ACCESS, current_sid),)
    )


def native_path_allowed(path):
    drive, tail = ntpath.splitdrive(path)
    return (
        len(drive) == 2 and drive[0].isalpha() and drive[1] == ":"
        and tail.startswith("\\") and not tail.startswith("\\\\")
        and ":" not in tail and ".." not in tail.split("\\")
    )


def _fail(operation):
    # Do NOT include raw Win32 errors, usernames, SIDs, paths or record bytes.
    raise WindowsAclUnavailable("Private Windows recovery unavailable: " + operation)


class SECURITY_ATTRIBUTES(ctypes.Structure):
    _fields_ = [("nLength", W.DWORD), ("lpSecurityDescriptor", ctypes.c_void_p), ("bInheritHandle", W.BOOL)]


class SID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [("Sid", ctypes.c_void_p), ("Attributes", W.DWORD)]


class TOKEN_USER(ctypes.Structure):
    _fields_ = [("User", SID_AND_ATTRIBUTES)]


class ACL_SIZE_INFORMATION(ctypes.Structure):
    _fields_ = [("AceCount", W.DWORD), ("AclBytesInUse", W.DWORD), ("AclBytesFree", W.DWORD)]


class ACE_HEADER(ctypes.Structure):
    _fields_ = [("AceType", W.BYTE), ("AceFlags", W.BYTE), ("AceSize", W.WORD)]


class ACCESS_ALLOWED_ACE(ctypes.Structure):
    _fields_ = [("Header", ACE_HEADER), ("Mask", W.DWORD), ("SidStart", W.DWORD)]


class BY_HANDLE_FILE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("dwFileAttributes", W.DWORD), ("ftCreationTime", W.FILETIME),
        ("ftLastAccessTime", W.FILETIME), ("ftLastWriteTime", W.FILETIME),
        ("dwVolumeSerialNumber", W.DWORD), ("nFileSizeHigh", W.DWORD),
        ("nFileSizeLow", W.DWORD), ("nNumberOfLinks", W.DWORD),
        ("nFileIndexHigh", W.DWORD), ("nFileIndexLow", W.DWORD),
    ]


class FILE_DISPOSITION_INFO(ctypes.Structure):
    _fields_ = [("DeleteFile", W.BYTE)]


class _Native:
    def __init__(self):
        if os.name != "nt":
            _fail("native Windows proof required")
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.a = ctypes.WinDLL("advapi32", use_last_error=True)
        p = ctypes.c_void_p
        pp = ctypes.POINTER(p)
        d = W.DWORD
        pd = ctypes.POINTER(d)
        h = W.HANDLE
        b = W.BOOL
        sz = ctypes.c_longlong
        self._bind(self.k, "GetCurrentProcess", h, [])
        self._bind(self.k, "GetCurrentThread", h, [])
        self._bind(self.k, "CloseHandle", b, [h])
        self._bind(self.k, "LocalFree", p, [p])
        self._bind(self.k, "CreateDirectoryW", b, [W.LPCWSTR, ctypes.POINTER(SECURITY_ATTRIBUTES)])
        self._bind(self.k, "CreateFileW", h, [W.LPCWSTR,d,d,ctypes.POINTER(SECURITY_ATTRIBUTES),d,d,h])
        self._bind(self.k, "GetFileType", d, [h])
        self._bind(self.k, "GetFileInformationByHandle", b, [h,ctypes.POINTER(BY_HANDLE_FILE_INFORMATION)])
        self._bind(self.k, "GetFinalPathNameByHandleW", d, [h,W.LPWSTR,d,d])
        self._bind(self.k, "GetDriveTypeW", d, [W.LPCWSTR])
        self._bind(self.k, "GetVolumeInformationW", b, [W.LPCWSTR,W.LPWSTR,d,pd,pd,pd,W.LPWSTR,d])
        self._bind(self.k, "WriteFile", b, [h,p,d,pd,p])
        self._bind(self.k, "ReadFile", b, [h,p,d,pd,p])
        self._bind(self.k, "FlushFileBuffers", b, [h])
        self._bind(self.k, "SetFilePointerEx", b, [h,sz,ctypes.POINTER(sz),d])
        self._bind(self.k, "GetFileSizeEx", b, [h,ctypes.POINTER(sz)])
        self._bind(self.k, "SetFileInformationByHandle", b, [h,d,p,d])
        self._bind(self.a, "OpenProcessToken", b, [h,d,ctypes.POINTER(h)])
        self._bind(self.a, "OpenThreadToken", b, [h,d,b,ctypes.POINTER(h)])
        self._bind(self.a, "GetTokenInformation", b, [h,d,p,d,pd])
        self._bind(self.a, "ConvertSidToStringSidW", b, [p,pp])
        self._bind(self.a, "IsValidSid", b, [p])
        self._bind(self.a, "GetLengthSid", d, [p])
        self._bind(self.a, "ConvertStringSecurityDescriptorToSecurityDescriptorW", b, [W.LPCWSTR,d,pp,pd])
        self._bind(self.a, "GetSecurityInfo", d, [h,d,d,pp,pp,pp,pp,pp])
        self._bind(self.a, "GetSecurityDescriptorControl", b, [p,ctypes.POINTER(W.WORD),pd])
        self._bind(self.a, "GetAclInformation", b, [p,p,d,d])
        self._bind(self.a, "GetAce", b, [p,d,pp])
        self.sid = self._current_sid()

    @staticmethod
    def _bind(dll, name, restype, argtypes):
        func = getattr(dll, name)
        func.restype = restype
        func.argtypes = argtypes

    def _sid_string(self, ptr):
        if not ptr or not self.a.IsValidSid(ptr):
            _fail("invalid SID")
        result = ctypes.c_void_p()
        if not self.a.ConvertSidToStringSidW(ptr, ctypes.byref(result)):
            _fail("SID conversion")
        try:
            return ctypes.wstring_at(result.value)
        finally:
            self.k.LocalFree(result)

    def _current_sid(self):
        token = W.HANDLE()
        # Do not silently use the process token if a thread is impersonating.
        if self.a.OpenThreadToken(self.k.GetCurrentThread(),0x0008,True,ctypes.byref(token)):
            self.k.CloseHandle(token)
            _fail("thread impersonation not allowed")
        if ctypes.get_last_error() != 1008:  # ERROR_NO_TOKEN
            _fail("thread token check")
        if not self.a.OpenProcessToken(self.k.GetCurrentProcess(),0x0008,ctypes.byref(token)):
            _fail("current token")
        try:
            size = W.DWORD()
            self.a.GetTokenInformation(token,1,None,0,ctypes.byref(size))
            if ctypes.get_last_error()!=122 or not 1<=size.value<=65536:
                _fail("token buffer")
            buffer = ctypes.create_string_buffer(size.value)
            if not self.a.GetTokenInformation(token,1,buffer,size.value,ctypes.byref(size)):
                _fail("token user")
            sid = ctypes.cast(buffer,ctypes.POINTER(TOKEN_USER)).contents.User.Sid
            return self._sid_string(sid)
        finally:
            self.k.CloseHandle(token)

    @contextmanager
    def _security_attributes(self):
        descriptor=ctypes.c_void_p()
        # Explicit owner and one protected allow ACE for the current user only.
        sddl=f"O:{self.sid}D:P(A;;FA;;;{self.sid})"
        if not self.a.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl,1,ctypes.byref(descriptor),None):
            _fail("explicit descriptor creation")
        try:
            attributes=SECURITY_ATTRIBUTES(ctypes.sizeof(SECURITY_ATTRIBUTES),descriptor,False)
            yield ctypes.byref(attributes)
        finally:
            self.k.LocalFree(descriptor)

    def _verify_security(self, handle):
        owner,dacl,descriptor=ctypes.c_void_p(),ctypes.c_void_p(),ctypes.c_void_p()
        status=self.a.GetSecurityInfo(handle,1,0x1|0x4,ctypes.byref(owner),None,ctypes.byref(dacl),None,ctypes.byref(descriptor))
        if status or not descriptor or not dacl:
            if descriptor: self.k.LocalFree(descriptor)
            _fail("owner/DACL read")
        try:
            control,revision=W.WORD(),W.DWORD()
            if not self.a.GetSecurityDescriptorControl(descriptor,ctypes.byref(control),ctypes.byref(revision)):
                _fail("DACL control")
            info=ACL_SIZE_INFORMATION()
            if not self.a.GetAclInformation(dacl,ctypes.byref(info),ctypes.sizeof(info),2) or info.AceCount!=1:
                _fail("DACL ACE count")
            ptr=ctypes.c_void_p()
            if not self.a.GetAce(dacl,0,ctypes.byref(ptr)) or not ptr:
                _fail("DACL ACE read")
            header=ctypes.cast(ptr,ctypes.POINTER(ACE_HEADER)).contents
            if header.AceType!=0 or header.AceSize<ctypes.sizeof(ACCESS_ALLOWED_ACE):
                _fail("DACL ACE type")
            ace=ctypes.cast(ptr,ctypes.POINTER(ACCESS_ALLOWED_ACE)).contents
            sid=ptr.value+ACCESS_ALLOWED_ACE.SidStart.offset
            if not self.a.IsValidSid(sid) or header.AceSize!=ACCESS_ALLOWED_ACE.SidStart.offset+self.a.GetLengthSid(sid):
                _fail("DACL ACE SID")
            actual=Ace(header.AceType,header.AceFlags,ace.Mask,self._sid_string(sid))
            if not descriptor_allowed(self._sid_string(owner),self.sid,control.value,[actual]):
                _fail("owner-only protected DACL mismatch")
        finally:
            self.k.LocalFree(descriptor)

    def _canonical(self, path):
        candidate=Path(path)
        if ".." in candidate.parts:
            _fail("relative traversal")
        p=Path(os.path.abspath(os.fspath(candidate)))
        project=Path(os.path.abspath(os.fspath(Path(__file__).parents[1])))
        if p==project or not p.is_relative_to(project):
            _fail("record directory outside project QA copy")
        if not native_path_allowed(str(p)):
            _fail("only local absolute drive paths")
        drive=p.drive+"\\"
        if self.k.GetDriveTypeW(drive)!=3:  # DRIVE_FIXED
            _fail("not a fixed local drive")
        fs=ctypes.create_unicode_buffer(32)
        flags=W.DWORD()
        if not self.k.GetVolumeInformationW(drive,None,0,None,None,ctypes.byref(flags),fs,len(fs)):
            _fail("volume ACL capability")
        if not flags.value&0x8 or fs.value.upper()!="NTFS":
            _fail("persistent NTFS ACL required")
        # No reparse ancestors. The parent must already exist; we never change
        # its permissions or create ancestor directories here.
        for ancestor in reversed(p.parents):
            if not ancestor.exists():
                _fail("parent absent")
            attributes=getattr(os.lstat(ancestor),"st_file_attributes",None)
            if attributes is None or attributes&ATTR_REPARSE:
                _fail("reparse ancestor")
        return p

    def _open(self,path,access,share,creation,flags,attributes=None):
        handle=self.k.CreateFileW(str(path),access,share,attributes,creation,flags,None)
        if handle in (None,ctypes.c_void_p(-1).value):
            _fail("exclusive handle open")
        return handle

    def _verify_handle(self,handle,path,*,directory):
        if self.k.GetFileType(handle)!=1:
            _fail("not a disk handle")
        info=BY_HANDLE_FILE_INFORMATION()
        if not self.k.GetFileInformationByHandle(handle,ctypes.byref(info)):
            _fail("file identity")
        attrs=info.dwFileAttributes
        if attrs&ATTR_REPARSE or bool(attrs&ATTR_DIRECTORY)!=directory or (not directory and info.nNumberOfLinks!=1):
            _fail("file type/reparse/hard link")
        resolved=ctypes.create_unicode_buffer(32768)
        length=self.k.GetFinalPathNameByHandleW(handle,resolved,len(resolved),0)
        if not 0<length<len(resolved):
            _fail("final handle path")
        actual=resolved.value
        if actual.startswith("\\\\?\\"):
            actual=actual[4:]
        if ntpath.normcase(ntpath.normpath(actual))!=ntpath.normcase(ntpath.normpath(str(path))):
            _fail("final path mismatch")
        self._verify_security(handle)
        return info.dwVolumeSerialNumber,(info.nFileIndexHigh<<32)|info.nFileIndexLow

    @contextmanager
    def directory(self,root,*,create=False):
        path=self._canonical(root)
        if create:
            with self._security_attributes() as attrs:
                ok=self.k.CreateDirectoryW(str(path),attrs)
                if not ok and ctypes.get_last_error()!=183:  # ERROR_ALREADY_EXISTS
                    _fail("private directory creation")
        # No share-delete: retain the verified directory while operating.
        handle=self._open(path,READ_CONTROL|READ_ATTRIBUTES,SHARE_READ|SHARE_WRITE,OPEN_EXISTING,
                          FILE_FLAG_OPEN_REPARSE_POINT|FILE_FLAG_BACKUP_SEMANTICS)
        try:
            self._verify_handle(handle,path,directory=True)
            yield path,handle
        finally:
            self.k.CloseHandle(handle)

    @staticmethod
    def _record_path(path,name):
        import re
        if not re.fullmatch(r"[a-f0-9]{32}[.]json",name):
            _fail("invalid record basename")
        return path/name

    def _read_bytes(self,handle):
        size=ctypes.c_longlong()
        if not self.k.GetFileSizeEx(handle,ctypes.byref(size)) or not 0<size.value<=MAX_RECORD:
            _fail("record size")
        if not self.k.SetFilePointerEx(handle,0,None,0):
            _fail("record offset")
        buf=ctypes.create_string_buffer(size.value)
        obtained=W.DWORD()
        if not self.k.ReadFile(handle,buf,size.value,ctypes.byref(obtained),None) or obtained.value!=size.value:
            _fail("record readback")
        return buf.raw

    def write_record(self,root,name,data):
        if not 0<len(data)<=MAX_RECORD: _fail("record size")
        with self.directory(root,create=True) as (path,dirhandle):
            record=self._record_path(path,name)
            with self._security_attributes() as attributes:
                handle=self._open(record,GENERIC_READ|GENERIC_WRITE|READ_CONTROL|READ_ATTRIBUTES,0,CREATE_NEW,
                                  FILE_FLAG_OPEN_REPARSE_POINT,attributes)
            try:
                volume,index=self._verify_handle(handle,record,directory=False)
                # No secret bytes are written until owner, exact DACL and file
                # identity have been verified through the exclusive handle.
                self._verify_handle(dirhandle,path,directory=True)
                payload=ctypes.create_string_buffer(data)
                sent=W.DWORD()
                if not self.k.WriteFile(handle,payload,len(data),ctypes.byref(sent),None) or sent.value!=len(data):
                    _fail("record write")
                if not self.k.FlushFileBuffers(handle):
                    _fail("record flush")
                if self._verify_handle(handle,record,directory=False)!=(volume,index):
                    _fail("record identity changed")
                self._verify_handle(dirhandle,path,directory=True)
                if self._read_bytes(handle)!=data:
                    _fail("record exact readback")
                return RecordIdentity(volume,index,hashlib.sha256(data).hexdigest())
            finally:
                self.k.CloseHandle(handle)

    def read_record(self,root,name):
        with self.directory(root) as (path,dirhandle):
            record=self._record_path(path,name)
            handle=self._open(record,GENERIC_READ|READ_CONTROL|READ_ATTRIBUTES,0,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT)
            try:
                volume,index=self._verify_handle(handle,record,directory=False)
                data=self._read_bytes(handle)
                self._verify_handle(dirhandle,path,directory=True)
                if self._verify_handle(handle,record,directory=False)!=(volume,index):
                    _fail("record identity changed on read")
                return data,RecordIdentity(volume,index,hashlib.sha256(data).hexdigest())
            finally:
                self.k.CloseHandle(handle)

    def retire_record(self,root,name,identity):
        with self.directory(root) as (path,dirhandle):
            record=self._record_path(path,name)
            handle=self._open(record,GENERIC_READ|READ_CONTROL|READ_ATTRIBUTES|DELETE,0,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT)
            try:
                volume,index=self._verify_handle(handle,record,directory=False)
                data=self._read_bytes(handle)
                actual=RecordIdentity(volume,index,hashlib.sha256(data).hexdigest())
                if actual!=identity:
                    _fail("retirement identity mismatch")
                self._verify_handle(dirhandle,path,directory=True)
                self._verify_handle(handle,record,directory=False)
                disposition=FILE_DISPOSITION_INFO(1)
                # Delete the verified handle itself, not a path after a race.
                if not self.k.SetFileInformationByHandle(handle,4,ctypes.byref(disposition),ctypes.sizeof(disposition)):
                    _fail("private record retirement")
            finally:
                self.k.CloseHandle(handle)


def windows_store():
    if os.getenv("AE_WINDOWS_RECOVERY_OPT_IN")!="1":
        _fail("explicit Windows recovery opt-in required after local ACL validation")
    return _Native()
