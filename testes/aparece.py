from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
LOGS=[]; lg=m.log_activation; m.log_activation=lambda t:(LOGS.append(t),lg(t))[1]
class Win(tk.Toplevel):
    def attributes(s,*x): return None if x and x[0]=='-toolwindow' else super().attributes(*x)
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+400'); pausa(r,.5); a.ready_sound.set(False)
D=lambda:json.loads(m.CONFIG.read_text('utf-8')); now=time.monotonic
S,E,Q,Z='Suporte | LAS-44 Nova','Águia | Metralhamento da Águia','Suporte | B/MD Pacote de C4','Suporte | MS-11 Silo individual'
for i,n in enumerate((S,E,Q,Z),3): a.rows[i][1].set(n); a.choose(i)
JOGO=[(0,0,1920,1080)]; Top=tk.Toplevel; o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:JOGO[0]; a.overlay=o; m.tk.Toplevel=Win; o.tick(); pausa(r,.5)
ve=lambda:bool(o.win and o.win.winfo_viewable()); fim=lambda n:(a.ui_timer_started(n),a.ui_timers[n].update(start=0,end=now()),a.ui_timer_step())
linha=lambda n:[x for x in a.ui_overlay_rows if x[1]==n and x[0].winfo_exists()][0]
def cores(n,s):
    c=set(); t=time.time()
    while time.time()-t<s: pausa(r,.05); c.add(str(linha(n)[0].cget('bg')))
    return c
ok(a.ready_peek.get() and ve(),'opção vem ligada; overlay ligado aparece como sempre')
print('OVERLAY DESLIGADO'); a.overlay_enabled.set(False); a.overlay_changed(); pausa(r,.5); ok(not ve(),'desligado: escondido')
t0=time.time(); fim(S); r.update(); ok(ve(),f'recarga terminou: aparece na hora ({(time.time()-t0)*1000:.0f} ms)'); foto('/tmp/ap.png')
c=cores(S,1.6); ok(c=={m.UI_READY_COLOR,linha(S)[2]} and cores(Q,.6)=={linha(Q)[2]},'pisca em verde só a linha dela')
ok(not a.overlay_enabled.get() and D()['overlay_enabled'] is False and a.ui_states()['overlay'][1].endswith('OFF'),'a chave do overlay continua desligada: '+a.ui_states()['overlay'][1])
while ve() and time.time()-t0<9: pausa(r,.05)
d=time.time()-t0; ok(5<=d<6.2,f'some sozinho depois de {d:.1f} s'); pausa(r,1); ok(not ve(),'e continua escondido')
fim(S); t0=time.time(); pausa(r,3); fim(Q); 
while ve() and time.time()-t0<12: pausa(r,.05)
d=time.time()-t0; ok(8<=d<9.2,f'outra pronta 3 s depois: fica até as duas piscarem ({d:.1f} s)')
a.ui_timer_started(E); a.ui_timers.pop(E,None); a.ui_rearm_start(now(),120); a.ui_timers[m.UI_REARM].update(end=now()); a.ui_timer_step(); pausa(r,.2); ok(ve() and m.UI_READY_COLOR in cores(E,1.2),'fim do rearme: aparece e pisca a Águia'); a.ui_timers_reset(); pausa(r,.5); ok(not ve(),'zerar recargas: some')
a.ui_timer_started(E); a.ui_timers[E]['end']=now(); a.ui_timer_step(); pausa(r,.5); ok(not ve(),'intervalo entre usos da Águia: não aparece'); a.ui_timers_reset()
R0='Geral | Reabastecimento'; fim(R0); pausa(r,.5); ok(not ve(),'estratégia que o overlay não mostra (linha 3): não aparece'); a.ui_timers_reset()
JOGO[0]=None; fim(S); pausa(r,.5); ok(not ve(),'jogo em segundo plano: não aparece por cima de outras janelas'); JOGO[0]=(0,0,1920,1080); a.ui_timers_reset()
print('OPÇÃO E COMBINAÇÕES'); a.ready_peek.set(False); a.ui_reset_changed(); fim(S); pausa(r,.5); ok(not ve() and D()['ready_peek'] is False,'opção desligada: não aparece, e fica salva'); a.ui_timers_reset(); a.ready_peek.set(True); a.ui_reset_changed()
fim(S); pausa(r,.4); a.ready_peek.set(False); a.ui_reset_changed(); pausa(r,.5); ok(not ve(),'desligar a opção no meio: some'); a.ready_peek.set(True); a.ui_reset_changed(); a.ui_timers_reset()
a.overlay_enabled.set(True); a.overlay_changed(); pausa(r,.5); fim(S); pausa(r,6.2); ok(ve(),'overlay ligado: pisca e continua na tela')
fim(S); pausa(r,.4); a.overlay_enabled.set(False); a.overlay_changed(); pausa(r,.6); ok(not ve(),'desligar pela chave no meio do aviso: some na hora')
a.overlay_seconds.set('3'); a.toggle_overlay_voice(); pausa(r,2); fim(S); t0=time.time(); pausa(r,2); v=ve(); 
while ve() and time.time()-t0<9: pausa(r,.05)
ok(v and 5<=time.time()-t0<6.3 and not a.overlay_enabled.get(),'chamado por voz e uma fica pronta no fim: não corta o aviso')
fim(S); pausa(r,1); a.toggle_overlay_voice(); pausa(r,.4); ok(a.overlay_enabled.get() and ve(),'comando de voz durante o aviso: abre pelo tempo dele'); a.toggle_overlay_voice(); pausa(r,.5); ok(not ve(),'comando de voz de novo: fecha')
a.capture_busy=True; fim(S); pausa(r,.5); ok(not ve(),'durante a captura de equipamento: não atrapalha'); a.capture_busy=False; a.ui_timers_reset()
ruim=[l for l in LOGS if 'Traceback' in str(l)]; ok(not er and not ruim and not o.failed,'sem erros '+str(er[:1])+str(ruim[:1])[-500:])
m.tk.Toplevel=Top; r.geometry('1000x650+0+0'); a.show_page('config'); pausa(r,.5); foto('/tmp/ap_cfg.png'); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
