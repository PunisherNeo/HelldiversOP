from base_teste import *
import tempfile,copy,hashlib,random
from PIL import Image,ImageDraw,ImageFilter
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; N=[0]
def ok(c,t): assert c,'FALHOU: '+t; N[0]+=1; print('  ok',t)
m.hotkey_loop=lambda s,stop,ev:ev.put(('hot_ready',len(s))); MB=[];ANS=[]
for f in('askyesno','askyesnocancel'): setattr(m.messagebox,f,lambda *a,f=f,**k:(MB.append(a),ANS.pop(0))[1])
m.subprocess=types.SimpleNamespace(run=lambda *a,**k:types.SimpleNamespace(stdout='[]'),TimeoutExpired=subprocess.TimeoutExpired)
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:print('   MENSAGEM:',a[1][:160]))
er=[]
def app(mod):
    global r,a
    r=mod.tk.Tk(); a=mod.App(r); a.license_session=licenca(mod); r.report_callback_exception=lambda *e:(er.append(e),mod.traceback.print_exception(*e)); pausa(r,.4)
app(m); r.geometry('1280x720+0+0'); a.show_page('estrategias'); pausa(r,.3)
print('largura minima real:',r.minsize())
R=I_+'/referencias/'; orig=lambda n:Image.open(R+hashlib.sha256(n.encode()).hexdigest()[:20]+'.png').convert('RGB')
# icone inventado, no estilo do jogo
def novo(size,cor=(88,178,209)):
    im=Image.new('RGB',(200,200),(4,20,30)); d=ImageDraw.Draw(im); d.rectangle((0,0,199,199),outline=cor,width=12); d.polygon([(100,30),(160,90),(40,90)],fill=(245,245,235)); d.ellipse((60,100,140,170),fill=cor); d.rectangle((92,90,108,180),fill=(245,245,235)); return im.resize((size,size),Image.LANCZOS)
def tela(icones,W=1920,H=1080,escuro=1):
    # disposicao da tela de equipamentos que o reconhecedor procura
    im=Image.new('RGB',(W,H),(22,26,30)); rnd=random.Random(3); d=ImageDraw.Draw(im)
    for _ in range(120): x,y=rnd.randrange(W),rnd.randrange(H); d.rectangle((x,y,x+rnd.randrange(20,200),y+rnd.randrange(4,60)),fill=tuple(rnd.randrange(18,60) for _ in range(3)))
    u=H/1080; gap=round(70*u); s=round(54*u); x=round(430*u); y=round(760*u); UIR=I_+'/referencias/ui/'
    for k in range(3):
        n=m.CATALOG[1+k][0]; im.paste(Image.open(UIR+hashlib.sha256(n.encode()).hexdigest()[:20]+'.png').convert('RGB').resize((s,s)),(x-gap*(2-k),y))
    size=round(gap*1.36); pitch=gap*1.4; x0=x-2*gap-gap*.04; y0=round(y+gap*1.02); pos=[]
    for j,ic in enumerate(icones): p=(round(x0+j*pitch),y0); im.paste(ic.resize((size,size),Image.LANCZOS),p); pos.append(p+(size,))
    return im,pos
print('ENCAIXE NA MOLDURA')
E=[n for n in m.CATALOG_MAP if n.startswith('Águia | ')]; O=[n for n in m.CATALOG_MAP if n.startswith('Orbital | ')]; G=[n for n in m.CATALOG_MAP if n.startswith('Sentinela | ')]
shot,pos=tela([novo(200),orig(O[0]),orig(E[0]),orig(G[0])]); shot.save('/tmp/jogo.png'); rnd=random.Random(1); pior=0; t0=time.time(); n=0
for x,y,s in pos:
    for _ in range(6):
        b=(x+rnd.randint(-9,9),y+rnd.randint(-9,9),s+rnd.randint(-12,14)); g=m.ui_snap(shot,b); e=max(abs(g[0]-x),abs(g[1]-y),abs(g[2]-s)); pior=max(pior,e); n+=1
print(f'  {n} marcações imprecisas: pior erro {pior:.1f} px, {1000*(time.time()-t0)/n:.0f} ms cada'); ok(pior<=3.5,'recorte encaixa na moldura')
liso=Image.new('RGB',(300,300),(30,30,30)); ok(m.ui_snap(liso,(50,50,90))==(50,50,90),'sem moldura, respeita a marcação')
print('CADASTRO')
total=len(m.CATALOG)-1; ok(a.ui_user_index is None and a.ui_total_var.get()=='119','começa vazio')
crop=[]
def usar(im,faz):
    def agir():
        w=[x for x in r.winfo_children() if isinstance(x,tk.Toplevel) and x.title().endswith('Recortar ícone')][0]; crop.append(w); r.update(); faz(w)
    r.after(300,agir); a.user_crop(im); r.update()
def arrasta(w):
    cv=[c for c in w.winfo_children() if isinstance(c,tk.Canvas)][0]; f=min(8,cv.winfo_width()/1920,cv.winfo_height()/1080); ox=(1920-cv.winfo_width()/f)/2; oy=(1080-cv.winfo_height()/f)/2; x,y,s=pos[0]
    c=lambda px,py:dict(x=round((px-ox)*f),y=round((py-oy)*f))
    cv.event_generate('<ButtonPress-1>',**c(x+3,y-5)); cv.event_generate('<B1-Motion>',**c(x+s+6,y+s+2)); cv.event_generate('<ButtonRelease-1>',**c(x+s+6,y+s+2)); r.update(); foto('/tmp/crop.png'); w.event_generate('<Return>'); 
a.user_new(); a.ui_user_vars['group'].set('Mochila'); usar(shot,arrasta); ok(a.ui_user_image is not None,'marcar com o mouse e usar o recorte')
ok('aceita' not in a.ui_user_note.cget('text'),'nota: '+a.ui_user_note.cget('text'))
a.ui_user_vars['group'].set('Sentinela'); ok(any('cor do ícone' in x for x in a.user_check()),'avisa cor de outra categoria'); a.ui_user_vars['group'].set('Suporte'); ok(not a.user_check(),'categoria certa, sem aviso')
ok(not a.user_save() and 'nome' in a.ui_user_note.cget('text'),'exige nome'); a.ui_user_vars['title'].set('BOM-30 Stone Burner'); ok(not a.user_save() and 'setas' in a.ui_user_note.cget('text'),'exige sequência')
for k in('Down','Right','Up','Left','BackSpace','Left','Left'): a.user_arrows(types.SimpleNamespace(keysym=k))
ok(a.ui_user_code=='DRULL','setas pelo teclado'); a.ui_user_vars['phrase'].set('atômica'); ok(a.user_save(),'salvar'); X='Suporte | BOM-30 Stone Burner'
ok(m.CATALOG_MAP[X]==('DRULL','atômica') and a.ui_total_var.get()=='120','entra no catálogo na hora'); d=m.UI_USER_DIR; ok((d/'estrategias.json').is_file() and len(list(d.glob('*.png')))==1 and str(d).startswith(cfg),'arquivos na pasta de estratégias'); pausa(r,.3); foto('/tmp/estr.png')
opts=a.ui_pickers[4].options; ok(X in opts and opts[opts.index(X)-1].startswith('Suporte | '),'aparece no seletor junto da categoria')
a.show_page('ops'); a.rows[3][1].set(X); a.choose(3); ok(a.slots[3]['code']=='DRULL' and a.rows[3][3].get()=='atômica','escolher na lista preenche setas e voz'); pausa(r,.3); foto('/tmp/ops_estr.png')
print('CAPTURA REAL (processo separado)')
import shutil
rec=tempfile.mkdtemp()
open('worker.py','w').write("from base_teste import *\nm=abrir(sys.argv[1],sys.argv[2]); sys.exit(m.recognize_capture_worker(sys.argv[3]))\n")
def captura(im):
    f=tempfile.mkdtemp(); im.save(f+'/capture.png','BMP'); t=time.time(); subprocess.run([sys.executable,'worker.py',EXE,cfg,f],check=True); x=json.load(open(f+'/result.json')); print('   ',[(q[0] or '?'+q[3],round(q[1],2)) for q in x['matches']],round(time.time()-t,1),'s',x['error'] or ''); return x
for W,H in((1920,1080),(2560,1440),(1366,768)):
    im,_=tela([novo(200),orig(O[0]),orig(E[0]),orig(G[0])],W,H); x=captura(im.filter(ImageFilter.GaussianBlur(.5))); ok([q[0] for q in x['matches']]==[X,O[0],E[0],G[0]],f'{W}x{H}: a estratégia nova é reconhecida com segurança')
a.review_icons(im,x['regions'],{},None,[tuple(q) for q in x['matches']],None); r.update(); ok([s['strategy'] for s in a.slots[3:7]]==[X,O[0],E[0],G[0]] and len(a.slots)==11,'confirmação automática preenche, com rearmar'); ok(m.overlay_items(a.cfg,a.slots)[0][:2]==(X,'atômica'),'aparece no overlay')
print('EDITAR, REABRIR, EXCLUIR')
a.profile_save(); a.show_page('estrategias'); a.user_show(0); a.ui_user_vars['title'].set('BOM-30 Queimador'); a.user_arrows(types.SimpleNamespace(keysym='Up')); ok(a.user_save(),'editar nome e setas'); Y='Suporte | BOM-30 Queimador'
ok(X not in m.CATALOG_MAP and a.slots[3]['strategy']==Y and a.slots[3]['code']=='DRULLU' and a.cfg['profiles'][a.cfg['profile']]['slots'][3]['strategy']==Y and not a.profile_dirty() and m.overlay_items(a.cfg,a.slots)[0][0]==Y,'lista, perfil e overlay acompanham'); ok(len(list(d.glob('*.png')))==1 and (d/m.ui_icon_name(Y)).is_file(),'imagem acompanha o nome')
a.user_new(); a.ui_user_vars['group'].set('Águia'); a.ui_user_vars['title'].set('Teste X'); a.ui_user_code='UDUD'; a.ui_user_vars['title'].set('metralhamento da águia'); ok(not a.user_save() and 'Já existe' in a.ui_user_note.cget('text'),'nome repetido é recusado'); a.ui_user_vars['title'].set('Teste X'); a.ui_user_code='URR'; ANS.append(False); ok(not a.user_save() and 'repetida' in MB[-1][0],'sequência repetida pede confirmação'); a.ui_user_code='UDUD'; ok(a.user_save() and 'Sem imagem' in a.ui_user_note.cget('text'),'sem imagem: salva e avisa')
a.rows[3][1].set(O[0]);a.choose(3);a.rows[5][1].set('Águia | Teste X'); a.choose(5); ok(len(a.slots)==11,'Águia cadastrada também cria o rearmar')
a.close(); m2=abrir(EXE,cfg); m2.hotkey_loop=m.hotkey_loop; m2.subprocess=m.subprocess; m2.messagebox=m.messagebox; app(m2); m=m2; ok(m.CATALOG_MAP[Y]==('DRULLU','atômica') and a.slots[5]['strategy']=='Águia | Teste X' and len(a.slots)==11,'reabrir mantém tudo')
a.active=True; a.user_new(); ok(a.ui_user_index!=-1,'bloqueado com os atalhos ativos'); a.active=False
a.user_show([u['name'] for u in m.UI_USER].index('Águia | Teste X')); ANS.append(True); a.user_delete(); ok('em uso' in MB[-1][1] and a.slots[5]['strategy']==m.CATALOG[0][0] and a.slots[5]['code']=='UDUD' and len(a.slots)==10,'excluir em uso: linha mantém as setas')
(d/'estrategias.json').write_text('{quebrado'); m3=abrir(EXE,cfg); ok(len(m3.CATALOG)==120,'arquivo corrompido não impede de abrir')
print('erros de interface:',len(er)); assert not er; print('TOTAL',N[0],'ok'); sys.stdout.flush(); os._exit(0)
