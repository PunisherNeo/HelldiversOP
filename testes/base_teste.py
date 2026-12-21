"""Carrega o exe gerado no Python daqui, com as chamadas do Windows simuladas."""
import sys,types,marshal,zlib,struct,ctypes,os,subprocess,time,pathlib,json,queue,threading
from unittest.mock import MagicMock
I_='/home/claude/hd_projeto/Helldivers OP 1.0/_internal'
class DLL(MagicMock):
    def __init__(s,*a,**k): super().__init__()
    def __bool__(s): return True
ctypes.WinDLL=DLL; ctypes.windll=DLL(); ctypes.WINFUNCTYPE=ctypes.CFUNCTYPE; ctypes.get_last_error=lambda:0; ctypes.WinError=lambda *a:OSError(a)
for m_ in('winreg','msvcrt','sounddevice','vosk'): sys.modules[m_]=MagicMock()
def abrir(exe,cfg):
    os.environ.update(APPDATA=cfg+'/R',LOCALAPPDATA=cfg+'/L',USERPROFILE=cfg); os.makedirs(cfg+'/L/SartiHD2Python',exist_ok=True)
    sys.frozen=True; sys._MEIPASS=I_
    d=open(exe,'rb').read(); ci=len(d)-88; _,pl,to,tl,_,_=struct.unpack('!8sIIII64s',d[ci:]); b=len(d)-pl; t=d[b+to:b+to+tl]; q=0
    while q<tl:
        n,pos,cl,ul,fl,tc=struct.unpack('!IIIIBc',t[q:q+18])
        if t[q+18:q+n].rstrip(b'\0')==b'HelldiversOP': co=marshal.loads(zlib.decompress(d[b+pos:b+pos+cl]))
        q+=n
    m=types.ModuleType('hd'); m.__file__=I_+'/HelldiversOP.pyw'; sys.modules['hd']=m
    exec(co,m.__dict__); antes=set(m.__dict__)
    cam=[k for k in co.co_consts if isinstance(k,types.CodeType) and k.co_filename=='HelldiversOP_v110.py'][0]
    novos={k.co_name for k in cam.co_consts if isinstance(k,types.CodeType)}
    m.colisao=sorted(novos&antes)
    exec(cam,m.__dict__); return m
def licenca(m,kind='lifetime'):
    s=m.LicenseSession.__new__(m.LicenseSession); s.data={'kind':kind,'exp':time.time()+86400*12} if kind else None; s.check=lambda:None
    return s
def pausa(r,t):
    e=time.time()+t
    while time.time()<e: r.update(); time.sleep(.01)
def foto(p): subprocess.run(['import','-window','root',p])
