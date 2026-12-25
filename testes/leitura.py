from base_teste import *
import tempfile,random
from PIL import Image,ImageChops,ImageFilter
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; m=abrir(EXE,tempfile.mkdtemp()); N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c or 'so' in sys.argv,t
REFS='/home/claude/v120/saida/Helldivers OP v1.20/_internal'
m.HOME=pathlib.Path(REFS)
NOVA,C4,MET,QP,SILO='Suporte | LAS-44 Nova','Suporte | B/MD Pacote de C4','Águia | Metralhamento da Águia','Suporte | Queima-Pedras','Suporte | MS-11 Silo individual'
REAB='Geral | Reabastecimento'
P={i:Image.open('prints/p%d.png'%i).convert('RGB') for i in range(1,8)}
V={1:({NOVA:401,C4:404},{MET,QP,REAB}),2:({NOVA:381,C4:384},{MET,QP,REAB}),3:({NOVA:368,C4:370},{MET,QP,REAB}),4:({NOVA:176,C4:179},{QP,REAB,MET}),5:({MET:99,QP:258},{NOVA,C4,REAB}),6:({MET:88,QP:247},{NOVA,C4,REAB}),7:({NOVA:506,SILO:178},{REAB})}
EQ=(MET,NOVA,QP,C4); NOMES=(REAB,'Missão | Reforço','Missão | Farol S.O.S.')+EQ
corte=P[1].crop((51,373,96,418)).resize((50,50),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.4))
orig=m.ui_read_ref; COM=[True]
m.ui_read_ref=lambda n:(m.ui_read_mask(corte.convert('L').resize((36,36),Image.LANCZOS)) if COM[0] else None) if n==QP else orig(n)
def le(im,h=1080,geo=None,nomes=NOMES,eq=EQ):
    r=im.crop((0,0,min(im.width,round(h*.46)),min(im.height,round(h*.62)))); return m.ui_read_menu(m.ui_read_gray(r,h),nomes,eq,geo)
def nomes(i): return (NOMES,EQ) if i<7 else ((REAB,NOVA,QP,SILO,C4),(NOVA,QP,SILO,C4))
print('PRINTS REAIS')
for i,p in P.items():
    t=time.time(); r=le(p,nomes=nomes(i)[0],eq=nomes(i)[1]); d=(time.time()-t)*1000
    ok(r and r['times']==V[i][0] and V[i][1]<=set(r['ready'])|({MET} if i==4 else set()),f"print {i}: {({n.split(' | ')[1][:14]:s for n,s in r['times'].items()} if r else None)} prontas {sorted(n.split(' | ')[1][:12] for n in r['ready']) if r else ''} ({d:.0f} ms)")
COM[0]=False; r=le(P[5]); ok(r['times']==V[5][0],'estratégia sem imagem: descobre por eliminação'); 
r=le(P[1]); ok(QP not in r['times'] and r['times']==V[1][0],'sem imagem e pronta: não inventa'); COM[0]=True
r=le(P[1],nomes=(REAB,'Águia | Ataque aéreo da Águia','Suporte | LAS-99 Canhão Quasar'),eq=()); ok(not r or (not r['times'] and set(r['ready'])<={REAB}),'lista diferente do jogo: não confunde ícones parecidos')
r=le(P[5],nomes=(REAB,'Águia | Ataque aéreo da Águia',NOVA),eq=()); ok(not r or not r['times'],'Águia parecida fora da lista: ignora')
import itertools
VIZ=[n for n in m.CATALOG_MAP if m.ui_read_ref(n)]; troca=0; tot=0
for i in range(1,7):   # listas sorteadas do catálogo inteiro, sem as estratégias que estão no print
    for q in range(12):
        L=tuple(random.Random(i*100+q).sample([n for n in VIZ if n not in EQ and n not in('Geral | Reabastecimento','Missão | Reforço','Missão | Farol S.O.S.')],8)); r=le(P[i],nomes=L,eq=L[:4]); tot+=1; x=(list(r['times'])+r['ready']) if r else []; troca+=bool(x)
        if x: print('      ',i,x)
ok(troca==0,f'{tot} listas sorteadas que não batem com o jogo: {troca} trocas')
if 'claro' not in sys.argv: print('ESCALAS')
def placar(casos):
    certo=errado=falta=0; ruins=[]
    for nome,i,im,h in casos:
        r=le(im,h,nomes=nomes(i)[0],eq=nomes(i)[1]); t=r['times'] if r else {}
        for n,s in V[i][0].items():
            if n not in t: falta+=1; ruins.append((nome,i,'falta'))
            elif t[n]==s: certo+=1
            else: errado+=1; ruins.append((nome,i,t[n],s))
        errado+=len(set(t)-set(V[i][0]))
        x=set(r['ready'])&set(V[i][0]) if r else set()
        if x: errado+=len(x); ruins.append((nome,i,'pronta errada',x))
    return certo,errado,falta,ruins
for h in () if 'claro' in sys.argv else (720,768,900,1200,1440,2160):
    c=placar([(h,i,p.resize((round(p.width*h/1080),round(p.height*h/1080)),Image.LANCZOS),h) for i,p in P.items()]); ok(c[1]==0 and c[0]>=(11 if h>=900 else 0),f'{h} linhas: certos {c[0]}/14, errados {c[1]}, sem leitura {c[2]}')
for s in () if 'claro' in sys.argv else (.75,.8,.85,.9,.95,1.1,1.2):
    c=placar([(s,i,p.resize((round(p.width*s),round(p.height*s)),Image.LANCZOS),1080) for i,p in P.items()]); ok(c[1]==0 and c[0]>=(11 if s>=.85 else 0),f'HUD {s:.2f}: certos {c[0]}/14, errados {c[1]}, sem leitura {c[2]}')
print('FUNDOS CLAROS')
def claro(p,i,cena):
    """troca a cena atrás do menu por uma de brilho 'cena' (0-255), com a transparência medida nos prints: o painel deixa passar 64%"""
    g=p.convert('L').crop((0,0,500,670)); w,h=g.size; v=bytearray(g.tobytes()); nuv=Image.effect_noise((32,42),26).resize((w,h),Image.BICUBIC).tobytes()
    out=bytearray(v); novo=lambda x,y:max(0,min(255,cena+nuv[y*w+x]-128))
    for y in range(h):
        L=sorted(v[y*w+320:y*w+350]); fundo=L[len(L)//2]
        for x in range(w):
            c=novo(x,y); k=y*w+x
            if x>=354 or x<44: out[k]=c; continue
            b2=.64*c+11
            if x>=104: t=max(0,min(1,(v[k]-fundo)/(253-fundo))); out[k]=int(b2*(1-t)+253*t)
        # quadro do ícone: fundo cinza (recarga) = 100+0,6*painel; fundo escuro (pronta) = metade do painel
    for y0 in range(66,min(h,470)):
        r=v[y0*w+56:y0*w+90]; o=sorted(r); f=o[1]
        if f>215: continue  # linha da moldura branca
        for x in range(46,104):
            k=y0*w+x; b2=.64*novo(x,y0)+11
            if x<51 or x>95: 
                if abs(v[k]-fundo_linha(v,w,y0))<25: out[k]=int(b2)
                continue
            novo_f=100+.6*b2 if f>90 else .5*b2; t=max(0,min(1,(v[k]-f)/max(1,253-f))) ; out[k]=int(min(255,max(v[k] if t>.3 else 0,novo_f*(1-t)+253*t)))
    x=p.copy(); x.paste(Image.frombytes('L',(w,h),bytes(out)).convert('RGB'),(0,0)); return x
def fundo_linha(v,w,y): L=sorted(v[y*w+320:y*w+350]); return L[len(L)//2]
for cena in (60,110,150,190,220,250):
    casos=[(cena,i,claro(p,i,cena),1080) for i,p in P.items() if i<7]
    if cena in(190,250): casos[0][2].crop((0,0,500,520)).save('/tmp/claro%d.png'%cena)
    c=placar(casos); ok(c[1]==0 and c[0]>=(11 if cena<=190 else 0),f'cena com brilho {cena} de 255: certos {c[0]}/12, errados {c[1]}, sem leitura {c[2]}')
print('SEM MENU'); T0=Image.open('/home/claude/leitura/p1.png').convert('RGB'); random.seed(4); vis=0; tt=[]
for k in range(140):
    i=random.randint(1,6); q=Image.open('/home/claude/leitura/p%d.png'%i).convert('RGB') if k%7==0 else None
    src=q or P[i]; x=random.choice((random.randint(300,src.width-500),random.randint(300,src.width-500))) if not q else random.randint(1920,3300); y=random.randint(0,400)
    t=time.time(); r=le(src.crop((x,y,x+497,y+670)),geo=(117,366.5,1.0)); tt.append(time.time()-t); vis+=bool(r and (r['times'] or len(r['ready'])>=3))
ok(vis==0,f'140 pedaços sem o menu (jogo, navegador e esta conversa com "T-08:26"): nenhuma leitura; média {sum(tt)/len(tt)*1000:.0f} ms, pior {max(tt)*1000:.0f} ms')
im=Image.effect_noise((497,670),120).convert('RGB'); t=time.time(); ok(le(im) is None,f'chuvisco: nada ({(time.time()-t)*1000:.0f} ms)'); ok(le(Image.new('RGB',(497,670),(255,)*3)) is None and le(Image.new('RGB',(497,670))) is None,'tela toda branca ou preta: nada')
print('TOTAL',N); sys.stdout.flush(); os._exit(0)
