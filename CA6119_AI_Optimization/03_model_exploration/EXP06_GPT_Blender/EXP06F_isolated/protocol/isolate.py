"""Launch an offline copy of Blender under a disposable Windows AppContainer."""
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

base = Path(__file__).resolve().parent
runtime = base/'runtime'
job = base/('check' if sys.argv[1]=='probe.py' else 'execution')
program = runtime/'blender.exe'
script = sys.argv[1]
assert script in ['probe.py','generate.py']
assert job.resolve().parent == base and runtime.resolve().parent == base
profile = 'LocalMeshTrial.'+uuid.uuid4().hex
kernel = C.WinDLL('kernel32',use_last_error=True)
user = C.WinDLL('userenv',use_last_error=True)
security = C.WinDLL('advapi32',use_last_error=True)
ptr = C.c_void_p
size = C.c_size_t

class SecurityCapabilities(C.Structure):
    _fields_ = [('AppContainerSid',ptr),('Capabilities',ptr),
                ('CapabilityCount',W.DWORD),('Reserved',W.DWORD)]

class StartupInfoEx(C.Structure):
    _fields_ = [('cb',W.DWORD),('lpReserved',ptr),('lpDesktop',ptr),('lpTitle',ptr),
                ('geometry',W.DWORD*7),('dwFlags',W.DWORD),('wShowWindow',W.WORD),
                ('cbReserved2',W.WORD),('lpReserved2',ptr),('hStdInput',W.HANDLE),
                ('hStdOutput',W.HANDLE),('hStdError',W.HANDLE),('lpAttributeList',ptr)]

class ProcessInfo(C.Structure):
    _fields_ = [('process',W.HANDLE),('thread',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]

def check(result):
    if not result:
        raise C.WinError(C.get_last_error())

def access(folder, rights):
    subprocess.run(['icacls',str(folder),'/grant','*'+sid_text.value+':(OI)(CI)'+rights],
                   check=True,stdout=subprocess.DEVNULL)

sid = ptr()
sid_text = W.LPWSTR()
hr = user.CreateAppContainerProfile(profile,profile,profile,None,0,C.byref(sid))
if hr:
    raise OSError(f'CreateAppContainerProfile returned {hr & 0xffffffff:08x}')
try:
    check(security.ConvertSidToStringSidW(sid,C.byref(sid_text)))
    access(runtime,'RX')
    access(job,'M')
    caps = SecurityCapabilities(sid,None,0,0)
    amount = size()
    kernel.InitializeProcThreadAttributeList(None,1,0,C.byref(amount))
    attrs = C.create_string_buffer(amount.value)
    check(kernel.InitializeProcThreadAttributeList(attrs,1,0,C.byref(amount)))
    check(kernel.UpdateProcThreadAttribute(attrs,0,0x00020009,C.byref(caps),C.sizeof(caps),None,None))
    start = StartupInfoEx()
    start.cb = C.sizeof(start)
    start.dwFlags = 1
    start.wShowWindow = 0
    start.lpAttributeList = C.addressof(attrs)
    args = [str(program),'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P',str(job/script)]
    line = C.create_unicode_buffer(subprocess.list2cmdline(args))
    env = {key:os.environ[key] for key in ['SystemRoot','WINDIR','SystemDrive','COMSPEC','NUMBER_OF_PROCESSORS']}
    env.update(TMP=str(job),TEMP=str(job),USERPROFILE=str(job),LOCALAPPDATA=str(job),APPDATA=str(job),
               PATH=str(runtime)+';'+os.environ['SystemRoot']+'\\System32')
    block = C.create_unicode_buffer(''.join(f'{k}={v}\0' for k,v in sorted(env.items()))+'\0')
    proc = ProcessInfo()
    kernel.CreateProcessW.argtypes = [W.LPCWSTR,W.LPWSTR,ptr,ptr,W.BOOL,W.DWORD,ptr,W.LPCWSTR,ptr,ptr]
    check(kernel.CreateProcessW(str(program),line,None,None,False,0x08080400,
                                block,str(job),C.byref(start),C.byref(proc)))
    kernel.DeleteProcThreadAttributeList(attrs)
    try:
        kernel.WaitForSingleObject(W.HANDLE(proc.process),-1)
        status = W.DWORD()
        check(kernel.GetExitCodeProcess(W.HANDLE(proc.process),C.byref(status)))
    finally:
        kernel.CloseHandle(W.HANDLE(proc.process))
        kernel.CloseHandle(W.HANDLE(proc.thread))
    record = dict(profile=profile,sid=sid_text.value,capabilities=[],args=args,pid=proc.pid,
                  exit_code=status.value)
    print(json.dumps(record),flush=True)
    (base/'audit'/(script+'.json')).write_text(json.dumps(record,indent=2))
finally:
    kernel.LocalFree(sid_text)
    security.FreeSid(sid)
    result = user.DeleteAppContainerProfile(profile)
    if result:
        print('Profile removal status',hex(result & 0xffffffff))
sys.exit(0 if status.value == 0 else 1)

