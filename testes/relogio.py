from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
LOGS=[]; lg=m.log_activation; m.log_activation=lambda t:(LOGS.append(t),lg(t))[1]
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+400'); pausa(r,.5); a.ready_sound.set(False); now=time.monotonic
ok(m.ui_timer_font(11)==('HDOP Contador',11),'fonte do contador carregada')
Win=type('Win',(tk.Toplevel,),dict(attributes=lambda s,*x,**y:None,overrideredirect=lambda s,*x:None)); T0=tk.Toplevel; TELA=[0,0,1920,1080]
o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:tuple(TELA)
def des(**k):
    a.cfg['overlay_style']=dict(m.UI_OVERLAY_DEFAULT,**k); m.tk.Toplevel=Win
    try: o.render(m.overlay_items(a.cfg,a.slots))
    finally: m.tk.Toplevel=T0
    r.update()
S,E,Q,Z='Suporte | LAS-44 Nova','Águia | Metralhamento da Águia','Suporte | B/MD Pacote de C4','Suporte | MS-11 Silo individual'
for i,n in enumerate((S,E,Q,Z),3): a.rows[i][1].set(n); a.choose(i)
for i,t in ((3,'nova'),(4,'metralhamento'),(5,'explosivo'),(6,'silo')): a.rows[i][3].set(t)
a.save(); L=lambda n:[x[0] for x in a.ui_overlay_cool if x[1]==n and x[0].winfo_exists()][0]
def conta():
    a.ui_timers_reset(); t=now(); a.ui_timers.update({S:dict(start=t-9,end=t+401,total=410,kind='cool',checked=True),Z:dict(start=t+8,end=t+162,total=154,kind='cool'),Q:dict(start=t-9,end=t+44,total=410,kind='cool')}); a.ui_eagle_left[E]=0; a.ui_timer_paint(); r.update()
def abre(nome):
    w=o.win; w.geometry('+20+20'); w.deiconify(); w.lift(); pausa(r,.3); foto('/tmp/r_%s.png'%nome)
print('OVERLAY')
for nome,est in dict(vert=dict(cooldown=True),horiz=dict(layout='Horizontal',cooldown=True,name=False,title=False),horizn=dict(layout='Horizontal',cooldown=True,title=False),tema=dict(theme=[t for t in m.UI_OVERLAY_THEMES][-1],scale=130)).items():
    a.ui_timers_reset(); des(**est); h0,w0=o.win.winfo_reqheight(),o.win.winfo_reqwidth(); ok(not any(x[0].winfo_manager() for x in a.ui_overlay_cool),nome+': sem contagem, nada aparece'); conta(); h1,w1=o.win.winfo_reqheight(),o.win.winfo_reqwidth()
    ok(L(S).cget('text')=='6:41\u00a0✓' and L(Z).cget('text')=='↓\u00a00:08' and L(Q).cget('text')=='0:44' and L(E).cget('text')=='REARMAR',f'{nome}: textos certos; altura {h0}→{h1}, largura {w0}→{w1}'); ok(h1<=h0+4,nome+': o overlay não cresce para baixo'); abre(nome)
des(cooldown=True); conta(); ws=set()
for s in range(560,619): a.ui_timers[S].update(end=now()+s-.5); a.ui_timer_paint(); r.update_idletasks(); ws.add(L(S).winfo_reqwidth())
ok(len(ws)<=2,'60 segundos seguidos: a largura do tempo não treme '+str(ws))
a.ui_timers[S]['end']=now()-1; a.ui_timer_step(); ok(L(S).cget('text')=='PRONTA' and L(S).cget('fg')==m.UI_OK,'terminou: PRONTA em verde'); a.ui_timers_reset(); ok(not L(S).winfo_manager(),'zerou: some do overlay')
conta(); des(cooldown=True); ok(L(S).cget('text').startswith('6:4') and L(S).winfo_manager(),'overlay redesenhado no meio da contagem: o tempo já vem')
for i in range(7,10): n=[x for x in m.CATALOG_MAP if x.startswith('Suporte')][i+3]; a.rows[i][1].set(n); a.choose(i)
for W_,H_ in ((1920,1080),(1366,768),(1280,720)):
    TELA[2:]=[W_,H_]; a.ui_timers_reset(); des(layout='Horizontal',cooldown=True,scale=160,base=True); t=now(); a.ui_timers.update({n:dict(start=t-1,end=t+599,total=600,kind='cool',checked=True) for n,_,_ in m.overlay_items(a.cfg,a.slots)}); a.ui_timer_paint(); r.update(); ok(o.win.winfo_reqwidth()<=W_,f'11 estratégias contando, 160%, lado a lado: cabe em {W_} ({o.win.winfo_reqwidth()} px)')
TELA[2:]=[1920,1080]; o.win.withdraw()
print('TABELA'); a.ui_timers_reset(); C=a.ui_cool_cells; f0,h0,w0=str(C[3].cget('font')),C[3].winfo_height(),C[3].winfo_width(); conta(); pausa(r,.2)
ok(C[3].cget('text')=='6:41\u00a0✓' and 'Contador' in str(C[3].cget('font')) and C[4].cget('text')=='REARMAR','coluna com a fonte nova'); ok(C[3].winfo_height()==h0,'linhas da tabela não mudam de altura'); ok(all(c.winfo_reqwidth()<=c.winfo_width() for c in C[:7]),f'nada cortado na coluna ({w0}→{C[3].winfo_width()} px)')
r.geometry('1000x650+0+0'); a.show_page('ops'); pausa(r,.4); foto('/tmp/r_ops.png'); a.ui_timers_reset(); pausa(r,.3); ok(str(C[3].cget('font'))==f0,'fim: volta à fonte normal')
print('SEM A FONTE'); m.UI_TIMER_FONT['family']=('Segoe UI','bold'); des(cooldown=True); conta(); ok(L(S).cget('text')=='6:41\u00a0✓','sem o arquivo da fonte, usa a do Windows')
ruim=[l for l in LOGS if 'Traceback' in str(l)]; ok(not er and not ruim,'sem erros '+str(er[:1])+str(ruim[:1])[-500:]); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
