from base_teste import *
import tempfile,pathlib
EXE=sys.argv[1]; m=abrir(EXE,tempfile.mkdtemp()); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
from PIL import Image,ImageTk
I=pathlib.Path(EXE).resolve().parent/'_internal'; ok(sorted(p.name for p in (I/'icones').iterdir())==['comum.png','creditos.png','raro.png','super.png'],'os quatro arquivos vão no pacote')
feitas=[]; PI=ImageTk.PhotoImage
class Espia(PI):
    def __init__(s,im=None,**k): feitas.append(im.copy() if hasattr(im,'copy') else im); super().__init__(im,**k)
def icones(raiz):
    sys._MEIPASS=str(raiz); feitas.clear(); ImageTk.PhotoImage=Espia
    try: z=m.ui_cost_icons(r)
    finally: ImageTk.PhotoImage=PI
    return z,[f.convert('RGBA') for f in feitas]
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e)
z,novos=icones(I); ok(len(novos)==8 and len({f.size for f in novos})==1,'oito imagens do mesmo tamanho '+str(novos[0].size))
def cor(im):
    p=[c for c in im.getdata() if c[3]>200] or [c for c in im.getdata() if c[3]>90]; return tuple(sum(c[i] for c in p)//len(p) for i in range(3))
C=[cor(f) for f in novos[:4]]; print('   ',C)
ok(C[0][1]>200>C[0][0] and C[1][0]>200>C[1][1]>C[1][2] and C[2][0]>200 and C[2][2]>150>C[2][1] and C[3][0]>200 and C[3][1]>200>C[3][2],'ordem certa: comum verde, rara laranja, super rosa, requisição amarela')
ok(all(not [c for c in f.getdata() if c[3]>150 and max(c[:3])<90] for f in novos[:4]) and novos[0].getpixel((0,0))[3]<30,'fundo preto saiu'); ok(all(max(f.getchannel('A').getdata())<=115 for f in novos[4:]),'versão apagada para os outros níveis')
_,velhos=icones('/nao/existe'); ok(len(velhos)==8 and velhos[0].tobytes()!=novos[0].tobytes(),'sem os arquivos: usa os desenhos antigos, sem erro')
ruim=pathlib.Path(tempfile.mkdtemp()); (ruim/'icones').mkdir(); (ruim/'icones'/'comum.png').write_bytes(b'x'); _,q=icones(ruim); ok(q[0].tobytes()==velhos[0].tobytes(),'arquivo estragado: também cai no antigo')
sys._MEIPASS=str(I); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+0'); a.show_page('nave'); pausa(r,.5); a.ui_ship_click('hangar',2); pausa(r,.4); foto('/tmp/i_nave.png'); ok(not er,'sem erros '+str(er[:1])); r.geometry('1400x820+0+0'); pausa(r,.5); foto('/tmp/i_grande.png'); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
