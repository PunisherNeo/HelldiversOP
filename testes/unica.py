# Um programa aberto por vez: logica com um Windows de mentira (mutex e eventos). O exe real foi provado no Wine.
from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; m=abrir(EXE,tempfile.mkdtemp()); N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
class Win:
    """dono: quem segura o mutex; ev: eventos por nome"""
    def __init__(s): s.dono=None; s.ev={}; s.cx=[]; s.resp=7; s.nega=False; s.lock=threading.RLock()
class K:
    def __init__(s,w,eu): s.w,s.eu=w,eu
    def CreateMutexW(s,a,b,n): return None if s.w.nega and s.w.dono not in(None,s.eu) else 'M'
    def CreateEventW(s,a,man,ini,n):
        if s.w.nega and s.w.dono not in(None,s.eu): return None
        s.w.ev.setdefault(n,[threading.Event(),man]); return n
    def SetEvent(s,n): s.w.ev[n][0].set(); return 1
    def ResetEvent(s,n): s.w.ev[n][0].clear(); return 1
    def pega(s,h):
        if h=='M':
            with s.w.lock:
                if s.w.dono in(None,s.eu): s.w.dono=s.eu; return True
                return False
        e,man=s.w.ev[h]; r=e.is_set()
        if r and not man: e.clear()
        return r
    def WaitForSingleObject(s,h,ms):
        fim=time.monotonic()+min(ms/1000,60)
        while True:
            if s.w.dono=='saiu' and s.eu=='A' and h!='M': return 0xFFFFFFFF
            if s.pega(h): return 0
            if time.monotonic()>=fim: return 0x102
            time.sleep(.005)
    def WaitForMultipleObjects(s,n,hs,al,ms):
        fim=time.monotonic()+ms/1000
        while time.monotonic()<fim:
            for i in range(n):
                if s.pega(hs[i]): return i
            time.sleep(.005)
        return 0x102
class U:
    def __init__(s,w): s.w=w; s.fg=[]
    def AllowSetForegroundWindow(s,p): return 1
    def MessageBoxW(s,h,t,c,f): s.w.cx.append((t,f)); return s.w.resp
class Arr:
    def __mul__(s,n): return lambda *a:a
W0=m.W; m.W=type('W',(),dict(__getattr__=lambda s,n:Arr() if n=='HANDLE' else getattr(W0,n)))()
MOSTRA=[]; pronto=[True]; m.ui_single_show=lambda u:pronto[0] and (MOSTRA.append(1) or True); m.UI_SINGLE['wait']=2
def abre(w,quem): m.ui_single_api=lambda:(K(w,quem),U(w)); t=time.monotonic(); r=m.ui_single_start(); return r,time.monotonic()-t
w=Win(); ok(abre(w,'A')[0] is True and w.dono=='A','o primeiro abre'); r,t=abre(w,'B'); ok(r is False and MOSTRA==[1] and t<.5 and not w.cx,'o segundo mostra o primeiro e fecha, sem pergunta (%.0f ms)'%(t*1000)); ok(abre(w,'C')[0] is False and len(MOSTRA)==2,'e o terceiro também')
pronto[0]=False; threading.Timer(.7,lambda:pronto.__setitem__(0,True)).start(); r,t=abre(w,'B'); ok(r is False and t>.6 and not w.cx,'primeiro ainda abrindo (sem janela): o segundo espera e fecha')
pronto[0]=False; threading.Timer(.5,lambda:setattr(w,'dono',None)).start(); ok(abre(w,'B')[0] is True and w.dono=='B','primeiro fechando: o segundo espera e assume')
w=Win(); w.dono='X'; r,t=abre(w,'B'); ok(r is False and len(w.cx)==1 and 'não respondeu' in w.cx[0][0] and w.cx[0][1]&0x100,'travado: pergunta, com Não marcado'); w.resp=6; ok(abre(w,'B')[0] is True,'travado e respondeu Sim: abre')
w=Win(); w.dono='X'; w.nega=True; ok(abre(w,'B')[0] is False and len(w.cx)==1,'aberto como administrador: não dá para avisar, pergunta'); threading.Timer(.4,lambda:setattr(w,'dono',None)).start(); w.cx.clear(); ok(abre(w,'B')[0] is True and not w.cx,'administrador fechando: assume sem perguntar')
src=open('parte20_unica.py',encoding='utf-8').read(); ok('len(sys.argv) == 1' in src,'voz, captura e atualização (com argumentos) não passam pela trava')
print('TOTAL',N); sys.stdout.flush(); os._exit(0)
