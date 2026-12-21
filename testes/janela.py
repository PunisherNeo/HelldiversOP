from base_teste import *
import tempfile
from PIL import Image
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
print('nomes que substituem globais:',m.colisao)
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:print('   MENSAGEM:',a[1][:160]))
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
JOGO,NOS=111,222
class U32:  # Windows simulado: quem esta na frente
    frente=JOGO; trocas=[]
    class _G:
        restype=None
        def __call__(s): return U32.frente
    GetForegroundWindow=_G()
    def GetWindowThreadProcessId(s,h,p): p._obj.value=os.getpid() if h.value==NOS else 999
    def SetForegroundWindow(s,h): U32.trocas.append(h.value); U32.frente=h.value
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); pausa(r,.4)
real=m.C.WinDLL; m.C.WinDLL=lambda n,*x,**k:U32() if n=='user32' else real(n)
S=['normal']; H=[]  # estado da janela principal como o Windows daria
def st(v=None):
    if v is None: return S[0]
    S[0]=v; H.append(v)
r.state=st; r.deiconify=lambda:st('normal'); r.iconify=lambda:st('iconic'); r.wm_withdraw=lambda:st('withdrawn')
m.grab_game_monitor=lambda *x:Image.new('RGB',(640,360)); a.meter_proc=None
seg=['Orbital | Ataque orbital de precisão','Águia | Metralhamento da Águia','Suporte | RS-422 Railgun','Sentinela | A/AC-8 Canhão automático sentinela']
def proc(img):  # no lugar do reconhecimento: a janelinha abre e assume o foco
    U32.frente=NOS; a.capture_busy=False; w=tk.Toplevel(r); w.grab_set() if 0 else None
    a.review_icons(img,[(0,0,.1,.1)]*4,{},None,[(n,.95,.2,n) if AUTO else ('',.5,.01,n) for n in seg],w)
a.process_print=proc
def janela(): return [w for w in r.winfo_children() if isinstance(w,tk.Toplevel) and w.winfo_viewable() and w.title()=='Estratégias reconhecidas']
def botao(w,t):
    for c in w.winfo_children():
        if isinstance(c,tk.Button) and c.cget('text').startswith(t): return c
        z=botao(c,t)
        if z: return z
def cap(glob,estado,auto,botao_=None,espera=.4):
    global AUTO
    AUTO=auto; S[0]=estado; H.clear(); U32.trocas.clear(); U32.frente=JOGO if glob else NOS; a.active=False
    a.capture_screen(glob) if glob else a.capture_screen(); pausa(r,espera if glob else 3.3)
    if botao_: botao(janela()[-1],botao_).invoke(); pausa(r,.3)
for e in('normal','zoomed','iconic'):
    cap(True,e,True); ok(S[0]==e and not H and U32.trocas==[JOGO] and a.slots[3]['strategy']==seg[0],f'atalho/voz, automática, janela {e}: não mexe na janela, foco volta ao jogo')
cap(True,'normal',False,'Confirmar'); ok(S[0]=='normal' and not H and U32.frente==JOGO,'atalho, confirmação manual: idem')
cap(True,'normal',False,'Cancelar'); ok(S[0]=='normal' and not H and U32.frente==JOGO,'atalho, cancelar: idem')
cap(True,'normal',False); AUTO=True; botao(janela()[-1],'Capturar novamente').invoke(); ok(U32.frente==JOGO,'capturar novamente: jogo volta para a frente antes da foto'); pausa(r,3.4); ok(S[0]=='normal' and not H and U32.frente==JOGO and a.capture_global is True,'e a janela continua aberta')
U32.frente=333; cap(True,'normal',False); U32.frente=333; U32.trocas.clear(); botao(janela()[-1],'Cancelar').invoke(); pausa(r,.2); ok(not U32.trocas,'se você já foi para outro programa, o foco não é tomado')
for e in('normal','zoomed'):
    cap(False,e,True); ok(H[0]=='withdrawn' and S[0]==e and not U32.trocas,f'botão, janela {e}: esconde para a foto e volta igual')
a.show_page('estrategias'); a.user_new(); a.user_crop=lambda im:None; S[0]='zoomed'; H.clear(); a.user_from_screen(); pausa(r,3.3); ok(H[0]=='withdrawn' and S[0]=='zoomed','Recortar da tela: volta maximizada')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
