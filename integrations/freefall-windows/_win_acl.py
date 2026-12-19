"""Windows ownership check for executables Freefall runs (the Codex CLI).

The POSIX check in providers/chatgpt.py asks: is this file or folder owned by
root or this user, and not writable by anyone else? This is the same question
for Windows, answered from the object's security descriptor:

- the owner must be this user, SYSTEM, the Administrators group or
  TrustedInstaller;
- no allow entry in the DACL may give write, delete or ownership rights to any
  other account. Inherit-only entries are skipped (they do not apply to the
  object itself); deny entries only take rights away, so they are skipped too;
- a missing (NULL) DACL means everyone has full access: not trusted.

Any failure to read the descriptor answers "not trusted" (fail closed).
ctypes only: no new dependency.
"""

from __future__ import annotations

import ctypes
import sys

SE_FILE_OBJECT = 1
OWNER_SECURITY_INFORMATION = 0x1
DACL_SECURITY_INFORMATION = 0x4
TOKEN_QUERY = 0x8
TOKEN_USER_CLASS = 1
INHERIT_ONLY_ACE = 0x8

# Allow-type ACEs: ACCESS_ALLOWED, ACCESS_ALLOWED_OBJECT, ACCESS_ALLOWED_CALLBACK,
# ACCESS_ALLOWED_CALLBACK_OBJECT. Their mask sits right after the 4-byte header.
_ALLOW_TYPES = {0x0, 0x5, 0x9, 0xB}

# Rights that let someone replace the file or plant one next to it.
_WRITE_RIGHTS = (
    0x00000002  # FILE_WRITE_DATA / FILE_ADD_FILE
    | 0x00000004  # FILE_APPEND_DATA / FILE_ADD_SUBDIRECTORY
    | 0x00000040  # FILE_DELETE_CHILD
    | 0x00010000  # DELETE
    | 0x00040000  # WRITE_DAC
    | 0x00080000  # WRITE_OWNER
    | 0x02000000  # MAXIMUM_ALLOWED
    | 0x10000000  # GENERIC_ALL
    | 0x40000000  # GENERIC_WRITE
)

SYSTEM = "S-1-5-18"
ADMINISTRATORS = "S-1-5-32-544"
TRUSTED_INSTALLER = "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"
CREATOR_OWNER = "S-1-3-0"  # placeholder for inheritance only
OWNER_RIGHTS = "S-1-3-4"  # applies to the owner, who is already checked

_user_sid: str | None = None


def available() -> bool:
    """True on Windows when the security API loads."""
    if sys.platform != "win32":
        return False
    try:
        _api()
    except (OSError, AttributeError):
        return False
    return True


def _api():
    from ctypes import wintypes

    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    advapi32.GetNamedSecurityInfoW.argtypes = [
        wintypes.LPCWSTR,
        ctypes.c_int,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(ctypes.c_void_p),
    ]
    advapi32.GetNamedSecurityInfoW.restype = wintypes.DWORD
    advapi32.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]
    advapi32.ConvertSidToStringSidW.restype = wintypes.BOOL
    advapi32.GetAce.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p)]
    advapi32.GetAce.restype = wintypes.BOOL
    advapi32.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
    advapi32.OpenProcessToken.restype = wintypes.BOOL
    advapi32.GetTokenInformation.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    advapi32.GetTokenInformation.restype = wintypes.BOOL
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    kernel32.LocalFree.restype = ctypes.c_void_p
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    return advapi32, kernel32


def _sid_str(advapi32, kernel32, psid) -> str | None:
    from ctypes import wintypes

    out = wintypes.LPWSTR()
    if not psid or not advapi32.ConvertSidToStringSidW(psid, ctypes.byref(out)):
        return None
    try:
        return out.value
    finally:
        kernel32.LocalFree(ctypes.cast(out, ctypes.c_void_p))


def current_user_sid() -> str | None:
    """The SID of the account this process runs as, or None."""
    global _user_sid
    if _user_sid:
        return _user_sid
    from ctypes import wintypes

    advapi32, kernel32 = _api()
    token = wintypes.HANDLE()
    if not advapi32.OpenProcessToken(kernel32.GetCurrentProcess(), TOKEN_QUERY, ctypes.byref(token)):
        return None
    try:
        size = wintypes.DWORD()
        advapi32.GetTokenInformation(token, TOKEN_USER_CLASS, None, 0, ctypes.byref(size))
        if not size.value:
            return None
        buf = ctypes.create_string_buffer(size.value)
        if not advapi32.GetTokenInformation(token, TOKEN_USER_CLASS, buf, size, ctypes.byref(size)):
            return None
        psid = ctypes.cast(buf, ctypes.POINTER(ctypes.c_void_p))[0]  # TOKEN_USER.User.Sid
        _user_sid = _sid_str(advapi32, kernel32, psid)
        return _user_sid
    finally:
        kernel32.CloseHandle(token)


def path_is_trusted(path: str) -> bool:
    """Owned by this user, SYSTEM, Administrators or TrustedInstaller, and no
    other account may write to it. False on any error."""
    if sys.platform != "win32":
        return False
    try:
        advapi32, kernel32 = _api()
        me = current_user_sid()
    except (OSError, AttributeError):
        return False
    if not me:
        return False
    trusted = {me, SYSTEM, ADMINISTRATORS, TRUSTED_INSTALLER}
    owner, dacl, sd = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
    err = advapi32.GetNamedSecurityInfoW(
        str(path),
        SE_FILE_OBJECT,
        OWNER_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
        ctypes.byref(owner),
        None,
        ctypes.byref(dacl),
        None,
        ctypes.byref(sd),
    )
    if err != 0:
        return False
    try:
        if _sid_str(advapi32, kernel32, owner) not in trusted:
            return False
        if not dacl.value:
            return False  # NULL DACL: everyone has full access
        ace_count = ctypes.cast(dacl, ctypes.POINTER(ctypes.c_uint16))[2]  # ACL.AceCount
        for i in range(ace_count):
            ace = ctypes.c_void_p()
            if not advapi32.GetAce(dacl, i, ctypes.byref(ace)):
                return False
            header = ctypes.cast(ace, ctypes.POINTER(ctypes.c_uint8))
            ace_type, ace_flags = header[0], header[1]
            if ace_type not in _ALLOW_TYPES or ace_flags & INHERIT_ONLY_ACE:
                continue
            mask = ctypes.cast(ace.value + 4, ctypes.POINTER(ctypes.c_uint32))[0]
            if not mask & _WRITE_RIGHTS:
                continue
            if ace_type in (0x5, 0xB):
                return False  # object ACEs carry a variable layout: do not guess
            sid = _sid_str(advapi32, kernel32, ace.value + 8)
            if sid is None:
                return False
            if sid in trusted or sid in (CREATOR_OWNER, OWNER_RIGHTS):
                continue
            return False
        return True
    finally:
        kernel32.LocalFree(sd)
