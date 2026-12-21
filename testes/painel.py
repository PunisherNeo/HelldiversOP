from base_teste import *
import tempfile,time,types
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:print('   MENSAGEM:',a[1][:160]))
m.messagebox.askyesno=lambda *a,**k:True
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c
def pausa(r,s):
    f=time.time()+s
    while time.time()<f: r.update(); time.sleep(.01)
class Win(tk.Toplevel):
    def attributes(s,*x): return None if x and x[0]=='-toolwindow' else super().attributes(*x)
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); r.geometry('1000x650+0+0'); pausa(r,.5)
B=[0,0,1920,1080]; Top=tk.Toplevel; o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:tuple(B); m.tk.Toplevel=Win; a.overlay=o
def textos(w):
    z=[]
    for c in w.winfo_children():
        if isinstance(c,tk.Label) and c.cget('text'): z.append(c.cget('text'))
        z+=textos(c)
    return z
o.tick(); pausa(r,.5); m.tk.Toplevel=Top
T=lambda:(pausa(r,.9),textos(o.win))[1]
def poe(i,n): a.rows[i][1].set(n); a.choose(i); r.update()
t=T(); print('   ',t); ok('RS-422 Railgun' in t and 'reforço' not in t,'sem captura: mostra as linhas 4 a 7 da lista')
poe(7,'Suporte | MG-43 Metralhadora' if 'Suporte | MG-43 Metralhadora' in m.CATALOG_MAP else [n for n in m.CATALOG_MAP if n.startswith('Suporte')][0]); n8=a.slots[7]['strategy'].split(' | ')[1]
t=T(); ok(n8 in t and len(t)==11,'linha 8 adicionada à mão aparece no painel já aberto: '+n8)
poe(4,'Águia | Metralhamento da Águia'); t=T(); ok('Metralhamento da Águia' in t and 'rearmar' in t and not any('380' in x for x in t),'troca à mão na linha 5 entra, a antiga sai, rearmar aparece')
a.rows[7][3].set('minha arma'); a.save(); ok('minha arma' in T(),'palavra de voz editada acompanha')
a.slots[8].update(code='DDUU',phrase='minha'); a.save(); t=T(); ok('Personalizada' in t,'linha personalizada, só com setas, aparece')
a.show_page('overlay'); pausa(r,.4); foto=lambda n:__import__('PIL.ImageGrab',fromlist=['x']).grab(xdisplay=os.environ['DISPLAY']).save(n); foto('/tmp/ov15.png')
a.ui_style['base'].set(True); a.ui_overlay_changed(); t=T(); ok(any('reforço'==x for x in t),'opção Linhas 1 a 3 inclui o reforço'); ok(json.loads(m.CONFIG.read_text('utf-8'))['overlay_style']['base'] is True,'opção fica salva')
poe(9,'Orbital | Ataque orbital de precisão'); a.ui_style['scale'].set(160); a.ui_style['arrows'].set(True); a.ui_overlay_changed(); T()
for W,H in((1920,1080),(1366,768),(1280,720)):
    B[2:]=W,H; o.content=None; T(); ok(o.win.winfo_reqheight()<=H,f'11 linhas a 160% cabem em {W}x{H}: {o.win.winfo_reqheight()} px')
B[2:]=1920,1080; a.ui_style['scale'].set(100); a.ui_style['base'].set(False); a.ui_style['arrows'].set(False); a.ui_overlay_changed()
poe(7,m.CATALOG[0][0]); a.save(); ok(n8 not in T(),'esvaziar a linha tira do painel')
a.profile_save() if hasattr(a,'profile_save') else a.save(); p=a.cfg['profile']; a.cfg['profiles']['Outro']=json.loads(json.dumps(a.profile_data())); s=a.cfg['profiles']['Outro']['slots']
for i in range(3,10): s[i].update(strategy=m.CATALOG[0][0],code='',phrase='')
x='Suporte | RS-422 Railgun'; s[9].update(strategy=x,code=m.CATALOG_MAP[x][0],phrase='trilho'); a.profile_apply('Outro'); t=T(); ok([q for q in t if q!='ESTRATÉGIAS  /  VOZ']==['RS-422 Railgun','trilho'],'trocar de perfil: painel mostra só o que o perfil tem')
ok(not o.failed and not er,'sem erros'); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
