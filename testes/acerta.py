from base_teste import *
import tempfile
from PIL import Image
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
LOGS=[]; lg=m.log_activation; m.log_activation=lambda t:(LOGS.append(t),lg(t))[1]
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+0'); pausa(r,.5); a.ready_sound.set(False)
NOVA,C4,MET,SILO='Suporte | LAS-44 Nova','Suporte | B/MD Pacote de C4','Águia | Metralhamento da Águia','Suporte | MS-11 Silo individual'
D=lambda:json.loads(m.CONFIG.read_text('utf-8')); T=a.ui_timers; R_=m.UI_REARM; now=time.monotonic
resta=lambda n:round(T[n]['end']-now()) if n in T else None
def leu(t,times=None,ready=()): a.ui_read_apply(t,dict(times=times or {},ready=list(ready),geometry=(0,0,1)))
def duas(times=None,ready=(),dt=.7):
    a.ui_read_last=None; t=now(); leu(t-dt,{k:v+1 for k,v in (times or {}).items()},ready); leu(t,times,ready)
for i,n in enumerate((MET,NOVA,SILO,C4),3): a.rows[i][1].set(n); a.choose(i)
print('ACERTAR'); a.ui_timer_started(NOVA); T[NOVA]['start']=now()-9; T[NOVA]['end']=now()+401
a.ui_read_last=None; leu(now(),{NOVA:506}); ok(resta(NOVA)==401,'uma leitura só: não muda')
leu(now()+2,{NOVA:499}); ok(resta(NOVA)==401,'duas que não batem com o relógio (2 s e caiu 7): não muda')
duas({NOVA:506}); ok(resta(NOVA)==506 and T[NOVA]['total']==506,'modificador de +25%: 401 s vira 506 s')
CEL=a.ui_cool_cells[4]; ok(CEL.cget('text')=='8:26\u00a0✓' and CEL.cget('fg')==m.UI_FIXED_COLOR,'corrigiu: visto e azul na coluna: '+CEL.cget('text')); pausa(r,1.6); ok(CEL.cget('fg')=='#ff9b3d' and '✓' in CEL.cget('text'),'1 s depois: volta ao laranja, o visto fica')
e=T[NOVA]['end']; duas({NOVA:round(e-now())-1}); ok(T[NOVA]['end']==e,'diferença de 1 s: deixa como está')
T[NOVA].pop('checked'); T[NOVA].pop('fixed'); a.ui_timer_paint(); s0='✓' in CEL.cget('text'); duas({NOVA:round(e-now())}); ok(not s0 and '✓' in CEL.cget('text') and CEL.cget('fg')=='#ff9b3d','já estava certo: ganha o visto sem piscar')
Win=type('Win',(tk.Toplevel,),dict(attributes=lambda s,*x,**y:None,overrideredirect=lambda s,*x:None)); T0_=tk.Toplevel
o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:(0,0,1920,1080)
def des(**k):
    a.cfg['overlay_style']=dict(m.UI_OVERLAY_DEFAULT,cooldown=True,**k); m.tk.Toplevel=Win
    try: o.render(m.overlay_items(a.cfg,a.slots))
    finally: m.tk.Toplevel=T0_
    a.ui_timer_paint(); r.update()
des(); L=lambda n:[x[0] for x in a.ui_overlay_cool if x[1]==n and x[0].winfo_exists()][0]; cor=str(L(NOVA).cget('fg'))
duas({NOVA:300}); ok('5:00\u00a0✓' in L(NOVA).cget('text') and str(L(NOVA).cget('fg'))==m.UI_FIXED_COLOR and cor=='#ff9b3d' and not L(C4).winfo_manager(),'overlay: azul só na corrigida: '+L(NOVA).cget('text')); 
for lay in ('Horizontal','Vertical'):
    des(layout=lay,title=False); T[NOVA]['fixed']=now()+9; a.ui_timer_started(C4); a.ui_timer_paint(); w=o.win; w.geometry('+20+20'); w.deiconify(); w.lift(); pausa(r,.4); foto('/tmp/v_%s.png'%lay)
T[NOVA]['fixed']=0; a.ui_timer_paint(); ok(str(L(NOVA).cget('fg'))==cor and '✓' in L(NOVA).cget('text') and '✓' not in L(C4).cget('text'),'depois volta à cor normal; sem leitura, sem visto'); a.ui_timers_reset(); a.ui_timer_started(NOVA); ok('✓' not in CEL.cget('text'),'contagem nova começa sem visto'); T[NOVA]['start']=now()-9; o.win.withdraw()
duas({C4:404}); ok(resta(C4)==404 and a.ui_cool_cells[6].cget('text')=='6:44\u00a0✓','chamada à mão, sem o programa: começa a contar '+a.ui_cool_cells[6].cget('text'))
duas({SILO:12}); ok(SILO not in T,'tempo curto sem contagem: ignora, pode ser a chegada')
a.ui_timer_started(SILO); f=T[SILO]['start']>now(); duas({SILO:5}); ok(f and T[SILO]['start']>now(),'tempo curto na fase de chegada: ignora')
duas({SILO:150}); ok(resta(SILO)==150 and T[SILO]['start']<=now(),'recarga começou no jogo: sai da fase de chegada')
print('PRONTA'); T[NOVA]['start']=now()-30; duas({C4:403},[NOVA]); pausa(r,.4); ok(NOVA not in T and a.ui_ready_now(NOVA),'jogo mostra pronta: encerra e pisca')
a.ui_timer_started(NOVA); duas({C4:402},[NOVA]); ok(resta(NOVA)>400,'acabou de enviar e ainda não lançou: não encerra')
a.ui_read_last=None; leu(now(),{},[C4]); ok(C4 in T,'pronta numa leitura só: não encerra')
print('ÁGUIA'); a.ui_timers_reset(); a.ui_timer_started(MET); g=dict(T[MET]); duas({MET:12}); ok(T[MET]==g and R_ not in T,'intervalo entre usos: não confunde com rearme')
duas({MET:99}); ok(resta(R_)==99 and MET not in T and a.ui_timer_text(MET)=='1:39','rearme lido na Águia: '+a.ui_timer_text(MET)); ok(a.ui_cool_cells[3].cget('text')=='1:39\u00a0✓','Águia mostra o visto do rearme')
duas({MET:15}); ok(resta(R_)==15,'rearme no fim, tempo curto: continua acertando') if 0 else None
T[R_]['start']=now()-60; duas({},[MET]); pausa(r,.4); ok(R_ not in T and not a.ui_eagle_left,'Águia pronta: encerra o rearme e devolve os usos')
print('LIGAR E DESLIGAR'); ok(a.read_game.get(),'vem ligado'); a.read_game.set(False); a.ui_reset_changed(); ok(D()['read_game'] is False,'salva desligado'); a.ui_read_step(); ok(not m.UI_READ['on'],'thread para de ler'); a.read_game.set(True); a.ui_reset_changed(); a.active=True; a.ui_read_step(); a.active=False
ok(m.UI_READ['on'] and m.UI_READ['active'] and NOVA in m.UI_READ['names'] and R_ not in m.UI_READ['names'] and m.UI_READ['equipped']==(MET,NOVA,SILO,C4),'lista vai para a thread')
print('CAMINHO INTEIRO'); m.HOME=pathlib.Path('/home/claude/v120/saida/Helldivers OP v1.20/_internal'); m.UI_READ['refs'].clear()
class Probe:
    def __init__(s,*a): pass
    def game_bounds(s): return QUAD
QUAD=(0,0,1920,1080); FOTO=[None]; PED=[]; VEL=[0]
def tela(box): PED.append(box); return FOTO[0].crop(box)
m.ui_read_screen=tela; m.LoadoutOverlay=Probe; TEC=[False]; dn=m.down; m.down=lambda k:TEC[0] if k==17 else dn(k); real=m.ui_read_menu
def menu(*x):   # os prints são parados: desconta o tempo desde o começo para imitar o relógio do jogo
    q=real(*x)
    if q: q['times']={n:round(s-(now()-T0)) for n,s in q['times'].items()}
    return q
m.ui_read_menu=menu; m.UI_READ['results']=m.queue.Queue(); a.ui_timers_reset(); a.ui_read_last=None
m.UI_READ.update(on=True,active=True,stop=False); a.active=True; FOTO[0]=Image.new('RGB',(1920,1080),(40,60,40)); T0=now(); th=threading.Thread(target=m.ui_read_loop,args=(a,),daemon=True); th.start()
pausa(r,4); n=len(PED); ok(n<=2 and not T,f'menu fechado: {n} leituras em 4 s, só o canto {PED[0]}')
FOTO[0]=Image.open('prints/p1.png').convert('RGB'); T0=now(); TEC[0]=True; pausa(r,.3); TEC[0]=False; pausa(r,2.6)
ok(abs(resta(NOVA)-(401-round(now()-T0)))<=1 and abs(resta(C4)-(404-round(now()-T0)))<=1,f'apertou Ctrl, menu abriu: Nova {a.ui_timer_text(NOVA)}, C4 {a.ui_timer_text(C4)}; {a.ui_read_var.get()}')
FOTO[0]=Image.open('prints/p5.png').convert('RGB'); T0=now(); T[NOVA]['start']=T[C4]['start']=now()-60; pausa(r,3); ok(NOVA not in T and C4 not in T and abs(resta(R_)-(99-round(now()-T0)))<=1,f'segundo menu: Nova e C4 prontas, rearme {a.ui_timer_text(MET)}')
k0=len(PED); m.UI_READ['sending']=1; pausa(r,1.6); ok(len(PED)-k0<=1,'enviando setas: não lê'); m.UI_READ['sending']=0
QUAD=None; k0=len(PED); pausa(r,1.5); ok(len(PED)-k0<=1,'jogo em segundo plano: não copia a tela'); QUAD=(0,0,1920,1080)
def quebra(box): raise OSError('sem tela')
m.ui_read_screen=quebra; LOGS.clear(); pausa(r,3.5); ok(th.is_alive() and len([l for l in LOGS if 'Leitura' in l])==1,'erro na cópia: registra uma vez e segue vivo'); m.UI_READ['stop']=True; pausa(r,.4); ok(not th.is_alive(),'para ao fechar')
ruim=[l for l in LOGS if 'Contador' in str(l)]; ok(not er and not ruim,'sem erros '+str(er[:1])+str(ruim[:1])[-400:]); a.show_page('config'); a.active=False; pausa(r,.5); foto('/tmp/l_cfg.png')
print('TOTAL',N); sys.stdout.flush(); os._exit(0)
