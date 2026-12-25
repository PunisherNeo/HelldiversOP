from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
MSG=[]
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:MSG.append(a[1]))
P=set(); m.down=lambda k:k in P; m.send_key=lambda *a,**k:None; m.send_virtual=lambda *a,**k:None
DONO={}; FILA={}; REG={}; OCUPADO=set()
class U:
    def GetAsyncKeyState(s,k): return 0x8000 if k in P else 0
    def RegisterHotKey(s,h,i,mod,key):
        c=(mod&~16384,key)
        if c in OCUPADO or c in REG.values(): return 0
        REG[i]=c; DONO[i]=threading.get_ident(); return 1
    def UnregisterHotKey(s,h,i): REG.pop(i,None); return 1
    def PeekMessageW(s,p,h,a,b,r):
        f=FILA.get(threading.get_ident())
        if r and f: p._obj.wParam=f.pop(0); return 1
        return 0
    def __getattr__(s,n): return lambda *a:0
class K:
    ev={}; bip=[]
    def CreateEventW(s,a,b,c,n): h=len(s.ev)+1; s.ev[h]=[n,False]; return h
    def SetEvent(s,h): s.ev[h][1]=True; return 1
    def ResetEvent(s,h): s.ev[h][1]=False; return 1
    def Beep(s,f,t): s.bip.append(f); return 1
    def __getattr__(s,n): return lambda *a:0
m.user32=U(); k=m.kernel32=K()
def tecla(mod,key):
    for i,c in list(REG.items()):
        if c==(mod,key): FILA.setdefault(DONO[i],[]).append(i); return True
    return False
mudo=lambda:[v[1] for v in k.ev.values() if v[0].endswith('_mudo')][0]
LOGS=[]; lg=m.log_activation; m.log_activation=lambda t:(LOGS.append(t),lg(t))[1]
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+0'); pausa(r,.6)
a.start_voice=lambda v:(setattr(a,'voice_proc',m.types.SimpleNamespace(poll=lambda:None,terminate=lambda:None,kill=lambda:None,wait=lambda *x,**y:0,stdout=None) if hasattr(m,'types') else __import__('types').SimpleNamespace(poll=lambda:None,terminate=lambda:None,kill=lambda:None,wait=lambda *x,**y:0,stdout=None)),setattr(a,'voice_ready',True))
a.voice.set(True)
# overlay de verdade, sem Windows
Win=type('Win',(tk.Toplevel,),dict(attributes=lambda s,*x,**y:None,overrideredirect=lambda s,*x:None)); T0=tk.Toplevel
o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:(0,0,1920,1080); a.overlay=o
def des():
    m.tk.Toplevel=Win
    try: o.render(m.overlay_items(a.cfg,a.slots))
    finally: m.tk.Toplevel=T0
    r.update()
def textos(w): return [str(c.cget('text')) for c in w.winfo_children() if isinstance(c,tk.Label)]+[t for c in w.winfo_children() for t in textos(c)]
D=lambda:json.loads(m.CONFIG.read_text('utf-8'))
E5,S,Q='Águia | Bomba de 500 kg da Águia','Suporte | MG-43 Metralhadora','Orbital | Ataque orbital de precisão'
for i,n in enumerate((S,E5 if E5 in m.CATALOG_MAP else [x for x in m.UI_EAGLE_USES if '500' in x][0],'Águia | Ataque aéreo da Águia',Q),3): a.rows[i][1].set(n); a.choose(i)
E5=a.slots[4]['strategy']; r.update()
print('TECLA DE SILENCIAR'); ok(not [1 for c in REG.values() if c==(2,120)],'pausado: a tecla não fica presa')
a.switch(); pausa(r,.7); ok(a.active and (2,120) in REG.values() and (6,120) in REG.values(),'ativo: Ctrl+F9 registrada, com e sem Shift '+str(MSG))
RM=[]; real=m.ui_original_run_macro; m.ui_original_run_macro=lambda s,i,kb=True,*x:RM.append((i,kb))
tecla(2,120); pausa(r,.6); des(); ok(m.UI_MUTE['on'] and mudo() and k.bip==[660,440],'um toque: silencia, avisa o microfone e toca o bipe descendo')
ok(a.ui_states()['voice'][1]=='Voz silenciada' and 'VOZ MUDA' in textos(o.win) and 'Ctrl+F9' in a.voice_status.var.get(),'barra, aba Voz e overlay mostram: '+a.voice_status.var.get())
foto('/tmp/mudo1.png') if 0 else None
a.run_macro(3,False); ok(RM==[],'fala atrasada não envia nada'); a.run_macro(3,True); ok(RM==[(3,True)],'atalho continua enviando')
a.cfg['overlay_style']=dict(m.UI_OVERLAY_DEFAULT,layout='Horizontal'); des(); ok('VOZ\nMUDA' in textos(o.win),'lado a lado também mostra')
a.switch(); pausa(r,.7); ok(not a.active and (2,120) not in REG.values() and m.UI_MUTE['on'],'pausar solta a tecla'); des(); ok('VOZ\nMUDA' not in textos(o.win),'pausado, o overlay não mostra o aviso')
a.switch(); pausa(r,.7); ok(a.ui_states()['voice'][1]=='Voz silenciada','reativar (como a captura faz) mantém o silêncio')
tecla(6,120); pausa(r,.6); des(); ok(not m.UI_MUTE['on'] and not mudo() and k.bip[2:]==[440,660] and 'VOZ\nMUDA' not in textos(o.win) and a.ui_states()['voice'][1]=='Voz ativa','com o Shift apertado também funciona: volta a ouvir, bipe subindo')
a.switch(); pausa(r,.7); OCUPADO.add((2,120)); a.switch(); pausa(r,.7); ok(a.active and 'já está em uso' in a.status.var.get(),'tecla ocupada por outro programa: atalhos ativam e avisa'); a.switch(); pausa(r,.7); OCUPADO.clear()
a.voice.set(False); pausa(r,.3); a.switch(); pausa(r,.7); ok(a.active and (2,120) not in REG.values(),'voz desligada: não ocupa a tecla'); a.switch(); pausa(r,.7); a.voice.set(True)
def aperta(cod,mods=(),sym='x'): P.clear(); P.update(mods); a.ui_mute_hot(__import__('types').SimpleNamespace(keysym=sym,keycode=cod)); P.clear()
aperta(a.slots[3]['key'],{17}); ok('já utilizado' in a.ui_mute_note.cget('text') and m.UI_MUTE['key']==120,'recusa atalho de estratégia')
aperta(119); ok(m.UI_MUTE['key']==119 and D()['mute_key']==119 and D()['mute_mod']==0 and a.mute_key_var.get()=='F8','trocar para F8: salva')
aperta(0,sym='BackSpace'); ok(D()['mute_key']==0 and a.mute_key_var.get()=='','apagar deixa sem tecla'); a.switch(); pausa(r,.7); ok(a.active and m.UI_MUTE_IDENT not in REG,'sem tecla: ativa normalmente'); a.switch(); pausa(r,.7)
a.ui_mute_toggle(); ok(m.UI_MUTE['on'] and a.ui_mute_button.text=='Voltar a ouvir','botão silencia e troca o texto'); a.ui_mute_toggle(); a.mute_beep.set(False); a.ui_mute_changed(); n=len(k.bip); a.ui_mute_toggle(); a.ui_mute_toggle(); pausa(r,.3); ok(len(k.bip)==n and D()['mute_beep'] is False,'bipe desligado: silencioso')
aperta(120,{17}); ok(D()['mute_key']==120 and D()['mute_mod']==2,'volta para Ctrl+F9')
print('PRONTA'); a.ready_sound.set(False); fim=lambda n:(a.ui_timers[n].update(end=time.monotonic(),start=0),a.ui_timer_step(),r.update())
a.cfg['overlay_style']=dict(m.UI_OVERLAY_DEFAULT); des(); C=a.ui_cool_cells; linha=lambda n:[x for x in a.ui_overlay_rows if x[1]==n and x[0].winfo_exists()][0]
a.ui_timer_started(S); fim(S); ok(C[3].cget('text')=='✔ pronta' and [t for t in textos(o.win) if 'pronta' in t],'coluna e overlay mostram pronta: '+[t for t in textos(o.win) if 'pronta' in t][0])
cores=set(); t0=time.time()
while time.time()-t0<1.6: pausa(r,.05); cores.add(str(linha(S)[0].cget('bg')))
ok(cores=={m.UI_READY_COLOR,linha(S)[2]} and str(linha(Q)[0].cget('bg'))==linha(Q)[2],'só a linha dela pisca'); 
while str(linha(S)[0].cget('bg'))!=m.UI_READY_COLOR: pausa(r,.05)
pausa(r,5); ok('pronta' not in C[3].cget('text') and not [t for t in textos(o.win) if 'pronta' in t] and str(linha(S)[0].cget('bg'))==linha(S)[2],'depois de 5 s volta ao normal: '+C[3].cget('text'))
a.ui_timer_started(S); fim(S); a.ui_timer_started(S); ok('pronta' not in C[3].cget('text'),'chamar de novo tira o aviso'); a.ui_timers_reset()
a.ui_timer_started(E5); a.ui_eagle_left[E5]=0; a.ui_rearm_start(time.monotonic(),120); fim(m.UI_REARM); ok(C[4].cget('text')==C[5].cget('text')=='✔ pronta','fim do rearme: todas as Águias piscam')
a.ui_timers_reset(); ok('pronta' not in C[4].cget('text'),'zerar limpa o aviso')
a.cfg['overlay_style']['ready']=False; des(); a.ui_timer_started(S); fim(S); cores=set(); t0=time.time()
while time.time()-t0<1.2: pausa(r,.05); cores.add(str(linha(S)[0].cget('bg')))
ok(len(cores)==1,'opção desligada: não pisca'); a.cfg['overlay_style']['ready']=True
a.cfg['overlay_style'].update(name=False,phrase=False,arrows=False); a.ui_timers_reset(); des(); a.ui_timer_started(S); fim(S); cores=set(); t0=time.time()
while time.time()-t0<1.2: pausa(r,.05); cores.add(str(linha(S)[0].cget('bg')))
ok(len(cores)==2,'overlay só com ícones também pisca'); a.cfg['overlay_style']=dict(m.UI_OVERLAY_DEFAULT)
print('PARTIDA NOVA'); names=[s['strategy'] for s in a.slots[3:7]]
a.ui_timers_reset(); a.apply_equipped(names); ok('zeradas' not in a.status.var.get(),'sem contagem: mensagem de sempre')
a.ui_timer_started(S); a.ui_timer_started(E5); a.apply_equipped(names); ok(not a.ui_timers and not a.ui_eagle_left and 'Recargas zeradas' in a.status.var.get(),'captura confirmada zera: '+a.status.var.get()[:75])
a.reset_on_capture.set(False); a.ui_reset_changed(); a.ui_timer_started(S); a.apply_equipped(names); ok(S in a.ui_timers and D()['reset_on_capture'] is False,'desligado: mantém a contagem'); a.reset_on_capture.set(True); a.ui_reset_changed()
ruim=[l for l in LOGS if 'Traceback' in str(l)]; ok(not er and not ruim,'sem erros, nem escondidos no registro '+str(er[:1])+str(ruim[:1])[-600:])
a.ui_style['layout'].set('Vertical'); a.ui_style['cooldown'].set(True); a.ui_overlay_changed(); a.show_page('voz'); pausa(r,.5); foto('/tmp/m_voz.png'); a.show_page('overlay'); pausa(r,.6); a.ui_wheel; [setattr(a,'_',c.yview_moveto(.45)) for c in [w for w in a.ui_frames['overlay'].winfo_children()[0].winfo_children() if isinstance(w,tk.Canvas)]]; pausa(r,.3); foto('/tmp/m_ov.png'); a.show_page('config'); pausa(r,.4); foto('/tmp/m_cfg.png')
a.show_page('ops'); r.geometry('+0+300'); a.active=True; a.voice_proc=1; m.ui_mute_set(True); a.ui_timers_reset(); a.ui_timer_started(Q); a.ui_timer_started(S); fim(S); a.ui_ready_until[S]+=30
for n,l in enumerate(('Horizontal','Vertical')):
    a.cfg['overlay_style']=dict(m.UI_OVERLAY_DEFAULT,layout=l,cooldown=True,title=False); des(); w=o.win; w.geometry('+20+20'); w.deiconify(); w.lift()
    pausa(r,.3)
    while str(linha(S)[0].cget('bg'))!=m.UI_READY_COLOR: pausa(r,.05)
    foto('/tmp/m_o%d.png'%n)
print('TOTAL',N); sys.stdout.flush(); os._exit(0)
