from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
P=set(); ENV=[]; m.send_key=lambda sc,ext=False,up=False:ENV.append((sc,up)); m.send_virtual=lambda k,up=False:ENV.append((k,up))
DONO={}; FILA={}; REG={}; OCUPADO=set()
class U:
    def GetAsyncKeyState(s,k): return 0x8000 if k in P else 0
    def RegisterHotKey(s,h,i,mod,key):
        c=(mod&~16384,key)
        if c in OCUPADO or c in REG.values(): return 0
        assert mod&16384; REG[i]=c; DONO[i]=threading.get_ident(); return 1
    def UnregisterHotKey(s,h,i): REG.pop(i,None); return 1
    def PeekMessageW(s,p,h,a,b,r):
        f=FILA.get(threading.get_ident())
        if r and f: p._obj.wParam=f.pop(0); return 1
        return 0
    def __getattr__(s,n): return lambda *a:0
m.user32=U()
def tecla(mod,key):
    for i,c in list(REG.items()):
        if c==(mod,key): FILA.setdefault(DONO[i],[]).append(i); return True
    return False
def roda(f,slot,soltar=None,tk_=0,presas=()):
    ENV.clear(); P.clear(); P.update(presas); R=[]; t0=time.time()
    if soltar: threading.Timer(soltar,P.clear).start()
    f(slot,True,threading.Event(),R.append,tk_) if f is m.execute else f(slot,threading.Event(),R.append,tk_); P.clear(); return R[0],len(ENV),time.time()-t0
s=dict(m.App.__init__.__globals__['CATALOG_MAP'] and {'index':3,'code':'DULR','interval':20,'mod':2,'key':52})
a0=roda(m.execute,s); ok(a0[1]==10 and 'enviada' in a0[0],'sem tecla nenhuma: envia')
a1=roda(m.execute,s,presas={16}); ok(a1[1]==10 and a1[2]<.6,f'LIGADO, Shift preso: envia na hora ({a1[2]:.1f} s)')
for k,n in((17,'Ctrl'),(18,'Alt'),(91,'Windows')):
    x=roda(m.execute,s,.5,presas={16,k}); ok(x[1]==10 and x[2]>.5,n+' preso: continua esperando soltar')
m.UI_SHIFT['on']=False; x=roda(m.execute,s,1,presas={16}); ok(x[1]==10 and x[2]>1,'DESLIGADO: espera soltar o Shift'); x=roda(m.execute,s,presas={16}); ok(x[1]==0 and 'Solte' in x[0],'DESLIGADO: desiste em 4 s, como antes'); m.UI_SHIFT['on']=True
x=roda(m.execute_action,{'output':71,'interval':20},.5,presas={16}); ok(x[2]>.5,'ação personalizada não mudou'); P.add(16); ok(m.down(16),'fora do envio, o Shift é lido normalmente (PTT)'); P.clear()
# programa inteiro
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:print('   MENSAGEM:',a[1][:200]))
real=m.hotkey_loop; r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); a.voice.set(False); r.geometry('1000x650+0+0'); pausa(r,.6)
ok(a.shift_send.get() is True,'vem ligado por padrão'); RM=[]; a.run_macro=lambda i,k:RM.append((i,k))
b=dict(REG); a.switch(); pausa(r,.6); ok(a.active,'atalhos ativos'); base=[c for c in REG.values() if c[0]==2]; com=[c for c in REG.values() if c[0]==6]
print('   normais',len(base),'com Shift',len(com)); n=sum(bool(q['code']) for q in a.slots[:10]); ok(len(com)==n,'uma versão com Shift por estratégia')
ok(tecla(2,52) and (pausa(r,.2) or RM==[(3,True)]),'Ctrl+4 chama a linha 4'); RM.clear(); ok(tecla(6,52) and (pausa(r,.2) or RM==[(3,True)]),'Ctrl+Shift+4 chama a mesma linha')
def achar(w,t):
    for c in w.winfo_children():
        if isinstance(c,m.ttk.Checkbutton) and str(c.cget('text')).startswith(t): return c
        z=achar(c,t)
        if z: return z
ch=achar(r,'Enviar estratégia com o Shift'); ok(not ch.instate(['disabled']),'dá para mudar com os atalhos ativos'); ch.invoke(); pausa(r,.2)
ok(not [c for c in REG.values() if c[0]==6] and len([c for c in REG.values() if c[0]==2])==len(base) and m.UI_SHIFT['on'] is False,'desligar ao vivo solta os atalhos com Shift e mantém os normais')
D=lambda:json.loads(m.CONFIG.read_text('utf-8')); ok(D()['shift_send'] is False,'fica salvo'); ch.invoke(); pausa(r,.2); ok(len([c for c in REG.values() if c[0]==6])==n and D()['shift_send'],'religar ao vivo')
a.switch(); pausa(r,.6); ok(not a.active and REG==b,'pausar solta todos')
# combinacao ocupada
OCUPADO.add((6,52)); a.switch(); pausa(r,.5); ok(a.active and (2,52) in REG.values(),'Ctrl+Shift+4 ocupado por outro programa: ativa normalmente'); a.switch(); pausa(r,.5); OCUPADO.clear()
a.slots[8].update(mod=6,key=52,code='DDUU'); a.switch(); pausa(r,.5); RM.clear(); tecla(6,52); pausa(r,.2); ok(a.active and RM==[(8,True)],'se outra linha usa Ctrl+Shift+4, ela tem prioridade'); a.switch(); pausa(r,.5)
OCUPADO.add((2,53)); a.switch(); pausa(r,.6); ok(not a.active,'atalho normal ocupado continua avisando'); OCUPADO.clear()
a.show_page('config'); pausa(r,.4); foto('/tmp/v17.png')
a.shift_send.set(False); a.ui_shift_changed(); ok(not er,'sem erros '+str(er[:1])); a.close() if 0 else None
m2=abrir(EXE,cfg); ok(m2.load_config()['shift_send'] is False,'continua desligado ao reabrir'); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
