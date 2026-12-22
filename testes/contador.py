from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
MSG=[]
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:MSG.append(a[1]))
m.send_key=lambda *a,**k:None; m.down=lambda k:False
I=tempfile.mkdtemp(); os.makedirs(I+'/sons'); sys._MEIPASS=I
MCI=[]
class WM:
    def mciSendStringW(s,cmd,*a): MCI.append(cmd); return 0
real=m.C.WinDLL; m.C.WinDLL=lambda n,*x,**k: WM() if n=='winmm' else real(n,*x,**k)
print('ENVIO')
def envia(slot,cancelar=False):
    ev=threading.Event(); R=[]
    if cancelar: ev.set()
    m.execute(dict(slot,interval=1),True,ev,R.append,0)
    if 'a' in globals():  # pula a fase de chegada (testada em chegada.py) para conferir a recarga
        a.ui_timer_tick() if 0 else a.ui_timer_step()
        for t_ in a.ui_timers.values():
            if t_['kind']=='cool' and t_['start']>time.monotonic(): t_['start']=time.monotonic(); t_['end']=t_['start']+t_['total']
    return R
s=dict(index=3,strategy='Suporte | MG-43 Metralhadora',code='DLDUUR',mod=2,key=52)
R=envia(s); ok(any('enviada' in x for x in R) and m.UI_DONE.get_nowait()==(3,'Suporte | MG-43 Metralhadora'),'sequência completa avisa a tela')
R=envia(s,True); ok(m.UI_DONE.empty(),'sequência cancelada não conta')
m.execute_action({'output':71,'interval':1},threading.Event(),lambda x:None,0); ok(m.UI_DONE.empty(),'ação personalizada não conta')
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); r.geometry('1000x650+0+0'); pausa(r,.6)
for i in range(3,10): a.rows[i][1].set(m.CATALOG[0][0]); a.choose(i)
for i,n in ((3,'Suporte | MG-43 Metralhadora'),(4,'Águia | Bomba de 500 kg da Águia'),(5,'Orbital | Ataque orbital de precisão'),(6,'Sentinela | A/MG-43 Metralhadora sentinela'),(7,'Mochila | SH-20 Mochila de escudo balístico')): a.rows[i][1].set(n); a.choose(i)
r.update(); C=a.ui_cool_cells
print('CONTAGEM')
envia(dict(a.slots[3],index=3)); pausa(r,.4); ok(C[3].cget('text')=='⏱ 8:00','MG-43 enviada: ⏱ 8:00 na coluna')
a.ui_ship_click('admin',2); a.ui_ship_click('ponte',5); envia(dict(a.slots[5],index=5)); pausa(r,.4)
ok(C[5].cget('text')=='⏱ 1:16','com Estímulo de Moral: Precisão conta 76 s (⏱ 1:16)')
t=a.ui_timers['Suporte | MG-43 Metralhadora']['end']; envia(dict(a.slots[3],index=3)); pausa(r,.3); ok(a.ui_timers['Suporte | MG-43 Metralhadora']['end']==t,'enviar de novo durante a recarga não reinicia')
open(I+'/sons/recarga_pronta.mp3','wb').write(b'x'); MCI.clear()
a.ui_timers['Orbital | Ataque orbital de precisão']['end']=time.monotonic()+.3; pausa(r,.8)
ok('play hdop_pronta from 0' in MCI and 'pronta de novo' in a.status.var.get(),'no fim: toca o som e avisa')
ok(C[5].cget('text')=='76 s','coluna volta a mostrar a recarga')
a.ready_sound.set(False); a.ui_ready_changed(); MCI.clear(); envia(dict(a.slots[6],index=6)); pausa(r,.3); a.ui_timers['Sentinela | A/MG-43 Metralhadora sentinela']['end']=time.monotonic()+.2; pausa(r,.6); ok(not MCI,'som desligado: termina em silêncio')
ok(json.loads(m.CONFIG.read_text('utf-8'))['ready_sound'] is False,'opção salva'); a.ready_sound.set(True); a.ui_ready_changed()
os.remove(I+'/sons/recarga_pronta.mp3'); MCI.clear(); envia(dict(a.slots[7],index=7)); pausa(r,.3); a.ui_timers['Mochila | SH-20 Mochila de escudo balístico']['end']=time.monotonic()+.2; pausa(r,.6)
ok(not MCI and not er,'sem o MP3: termina em silêncio, sem erro'); MSG.clear(); a.ui_ready_sound(test=True); ok(MSG and 'ainda não foi adicionado' in MSG[0],'Testar avisa que o som ainda não veio')
C[3].event_generate('<Button-1>') if 0 else a.ui_timer_clear(C[3].ui_name); pausa(r,.4); ok(C[3].cget('text')=='410 s' and 'Suporte | MG-43 Metralhadora' not in a.ui_timers,'clicar zera a contagem')
print('ÁGUIAS')
a.ui_ship_click('hangar',3); E5='Águia | Bomba de 500 kg da Águia'
envia(dict(a.slots[4],index=4)); pausa(r,.4); ok(a.ui_eagle_left[E5]==1 and C[4].cget('text').startswith('⏱'),'500 kg (2 usos com o módulo): gasta 1, conta o intervalo')
a.ui_timers[E5]['end']=time.monotonic(); pausa(r,.4); envia(dict(a.slots[4],index=4)); pausa(r,.4); ok(C[4].cget('text')=='rearmar' and C[4].cget('fg')==m.UI_ERR,'sem usos: mostra rearmar')
ok(a.slots[10]['strategy']==m.UI_REARM,'linha 11 existe'); envia(dict(a.slots[10],index=10)); pausa(r,.4); ok(C[10].cget('text')=='⏱ 2:00','rearme conta 120 s')
MCI.clear(); open(I+'/sons/recarga_pronta.mp3','wb').write(b'x'); a.ui_timers[m.UI_REARM]['end']=time.monotonic(); pausa(r,.5)
ok(not a.ui_eagle_left and C[4].cget('text')!='rearmar' and 'play hdop_pronta from 0' in MCI,'fim do rearme: usos voltam e toca o som')
a.ui_ship_click('hangar',5); envia(dict(a.slots[4],index=4)); pausa(r,.3); envia(dict(a.slots[10],index=10)); pausa(r,.4); ok(abs(a.ui_timers[m.UI_REARM]['total']-108)<1e-6,'rearmar antes de esgotar: 108 s')
print('OVERLAY')
style=lambda **k: [a.ui_style[x].set(v) for x,v in k.items()] and a.ui_overlay_changed()
nomes=lambda: [x[0] for x in m.overlay_items(a.cfg,a.slots)]
a.rows[8][1].set('Orbital | Laser orbital'); a.choose(8); r.update()
ok('Orbital | Laser orbital' in nomes() and m.UI_REARM in nomes(),'padrão: mostra a linha 9 e o rearme')
style(extras=False); ok(nomes()==['Suporte | MG-43 Metralhadora',E5,'Orbital | Ataque orbital de precisão','Sentinela | A/MG-43 Metralhadora sentinela',m.UI_REARM],'Linhas 8 a 10 desligado: só as 4 equipadas e o rearme')
a.rows[4][1].set(m.CATALOG[0][0]); a.choose(4); a.rows[9][1].set('Águia | Ataque aéreo da Águia'); a.choose(9); r.update()
ok(m.UI_REARM not in nomes() and 'Águia | Ataque aéreo da Águia' not in nomes(),'Águia só nas extras ocultas: o rearme também some')
ok(json.loads(m.CONFIG.read_text('utf-8'))['overlay_style']['extras'] is False,'opção salva')
B=[0,0,1920,1080]; o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:tuple(B)
class Win(tk.Toplevel):
    def attributes(s,*x): return None if x and x[0]=='-toolwindow' else super().attributes(*x)
T=m.tk.Toplevel; m.tk.Toplevel=Win; envia(dict(a.slots[3],index=3)); pausa(r,.3); o.render(m.overlay_items(a.cfg,a.slots)); m.tk.Toplevel=T; pausa(r,.6)
def todos(w):
    z=[w.cget('text')] if isinstance(w,tk.Label) else []
    for c_ in w.winfo_children(): z+=todos(c_)
    return z
t1=[x for x in todos(o.win) if '⏱' in x]; print('    overlay:',t1); ok(t1 and 'MG-43 Metralhadora' in t1[0],'overlay mostra a contagem ao lado do nome')
pausa(r,1.3); t2=[x for x in todos(o.win) if '⏱' in x]; ok(t2!=t1,'e ela anda: '+str(t2))
o.win.geometry('+0+0'); o.win.deiconify(); pausa(r,.4); foto('/tmp/ov_cont.png'); o.win.withdraw()
a.show_page('ops'); pausa(r,.4); foto('/tmp/ops_cont.png'); a.show_page('voz'); pausa(r,.4); foto('/tmp/voz_cont.png'); a.show_page('overlay'); pausa(r,.4); foto('/tmp/ovpag_cont.png')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
