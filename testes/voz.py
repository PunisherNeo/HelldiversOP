import sys; sys.path.append('/tmp/py312')
from base_teste import *
import tempfile,base64,io,numpy as np,soundfile as sf
from scipy.signal import resample_poly
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; m=abrir(EXE,tempfile.mkdtemp()); N=0
MOD=os.path.join(os.path.dirname(EXE) if os.path.dirname(EXE)!='saida' else '/home/claude/v117/saida/Helldivers OP v1.17','_internal','vosk-model-small-pt-0.3')
del sys.modules['vosk']; import vosk; m.MODEL=pathlib.Path(MOD)
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
IDX=json.load(open('/home/claude/vozteste/idx.json'))
def fala(p,v='faber',vol=1): 
    w=[i for i in IDX if i[2]==p and i[3]==v][0][0]; x,_=sf.read('/home/claude/vozteste/'+w,dtype='float32'); return resample_poly(x,3,1)*vol
sil=lambda s:np.zeros(int(48000*s))
ouv=[]; TECLA=[False]; BLOQ=[False]; EV=[]
class SD:
    PROG=[]
    @staticmethod
    def query_devices(d=None,kind=None): return dict(name='Mic',hostapi=0,default_samplerate=48000.0)
    @staticmethod
    def query_hostapis(i=0): return dict(name='WASAPI')
    class RawInputStream:
        def __init__(s,**k): s.k=k
        def __enter__(s):
            s.vivo=True; threading.Thread(target=s.toca,daemon=True).start(); return s
        def __exit__(s,*a): s.vivo=False
        def toca(s):
            x=np.concatenate([a for a,_ in SD.PROG]+[sil(1)]); x=x+np.random.default_rng(1).standard_normal(len(x))*.0006
            marcas=[]; p=0
            for a,f in SD.PROG:
                if f: marcas.append((p,f))
                p+=len(a)
            b=s.k['blocksize']; y=(np.clip(x,-1,1)*32767).astype(np.int16); t0=time.time()
            for i in range(0,len(y)-b,b):
                while marcas and marcas[0][0]<=i: marcas.pop(0)[1]()
                time.sleep(max(0,t0+i/48000-time.time())); s.k['callback'](y[i:i+b].tobytes(),b,None,None)
            SD.FIM.set()
sys.modules['sounddevice']=SD
def roda(prog,frases,key=0):
    SD.PROG=prog; SD.FIM=threading.Event(); out=io.StringIO(); EV.clear(); old=sys.stdout
    m.print=lambda *a,file=None,flush=None,**k: EV.append((time.time(),json.loads(a[0]))) if file is None else None
    m.down=lambda k:TECLA[0]
    arg=base64.b64encode(json.dumps(dict(phrases=frases,device=None,ptt_key=key,macro_gate='g' if key else None)).encode()).decode()
    m.kernel32=type('K',(),dict(OpenEventW=lambda s,*a:1,WaitForSingleObject=lambda s,*a:0 if BLOQ[0] else 258,CloseHandle=lambda s,*a:1))()
    th=threading.Thread(target=lambda:m.voice_worker(arg),daemon=True); th.start(); SD.FIM.wait(90); time.sleep(.8)
    return [(e[1][1][0],round(e[1][1][1],2)) for e in EV if e[1][0]=='voice_result'],[e[1] for e in EV if e[1][0] in('voice_ready','voice_error')]
F=['munição','laser','bombão','desescalador','gatling','painel','zerar recarga','xqzwv']
print('ESCUTA ABERTA')
R,P=roda([(sil(1.5),None),(fala('munição'),None),(sil(1.5),None),(fala('bombão','cadu',.05),None),(sil(1.5),None),(fala('desescalador','cadu'),None),(sil(1.5),None),(fala('zerar recarga'),None),(sil(1.5),None)],F)
print('   ',R,P); b=[p for p,s in R if s>=.55]
ok(b==['munição','bombão','desescalador','zerar recarga'],'reconhece comandos, inclusive palavra fora do modelo e microfone a 5% do volume')
ok(any(x[0]=='voice_ready' and 'xqzwv' in x[1] and 'bombão' not in x[1] for x in P),'avisa a palavra que nunca será reconhecida')
conv=[i for i in IDX if i[1]=='conv' and i[3]=='cadu'][:14]
R,P=roda([(sil(1),None)]+[z for i in conv for z in((resample_poly(sf.read('/home/claude/vozteste/'+i[0],dtype='float32')[0],3,1),None),(sil(.9),None))],F); print('   ',R)
ok(not [r for r in R if r[1]>=.55],'14 frases de conversa: nenhum comando')
print('SEGURAR PARA FALAR'); on=lambda:TECLA.__setitem__(0,True); off=lambda:TECLA.__setitem__(0,False)
x=fala('munição'); y=fala('laser'); corte=int(48000*.15)
R,P=roda([(sil(1),None),(fala('gatling'),None),(sil(1),None),(x[:corte],None),(x[corte:],on),(sil(.1),None),(sil(1.4),off),(y,on),(sil(1.2),off)],F,86); print('   ',R,P)
ok([r[0] for r in R]==['munição','laser'],'tecla apertada 0,15 s depois de começar a falar: ouve a palavra inteira; sem a tecla, não ouve nada')
R,P=roda([(sil(1),None),(x,on),(sil(.2),lambda:BLOQ.__setitem__(0,True)),(sil(.6),off),(sil(.5),lambda:BLOQ.__setitem__(0,False)),(y,on),(sil(1.2),off)],F,86); print('   ',R)
ok([r[0] for r in R]==['laser'],'sequência em andamento interrompe a fala, depois volta a ouvir')
print('SILENCIAR')
MUDO=[False]; class_K=None
def roda2(prog,key):
    global roda_k
    SD.PROG=prog; SD.FIM=threading.Event(); EV.clear(); nomes={}
    def abre(s,x,y,n): nomes[len(nomes)+1]=n; return len(nomes)
    m.kernel32=type('K',(),dict(OpenEventW=abre,WaitForSingleObject=lambda s,h,t:0 if (MUDO[0] and nomes[h].endswith('_mudo')) else 258,CloseHandle=lambda s,*a:1))()
    arg=base64.b64encode(json.dumps(dict(phrases=F,device=None,ptt_key=key,macro_gate='g')).encode()).decode()
    threading.Thread(target=lambda:m.voice_worker(arg),daemon=True).start(); SD.FIM.wait(90); time.sleep(.8)
    return [e[1][1][0] for e in EV if e[1][0]=='voice_result' and e[1][1][1]>=.55]
liga=lambda:MUDO.__setitem__(0,True); desl=lambda:MUDO.__setitem__(0,False)
R=roda2([(sil(1.5),None),(fala('munição'),None),(sil(1.5),None),(sil(.2),liga),(fala('bombão','cadu'),None),(sil(1.2),None),(sil(.6),desl),(fala('zerar recarga'),None),(sil(1.5),None)],0); print('   ',R)
ok(R==['munição','zerar recarga'],'escuta aberta: ignora só o que foi dito silenciado')
corte=int(48000*.5); z=fala('munição')
R=roda2([(sil(1.5),None),(z[:corte],None),(z[corte:],liga),(sil(1.5),None),(sil(1),desl)],0); ok(R==[],'silenciar no meio da palavra: descarta '+str(R))
R=roda2([(sil(1),None),(sil(.2),liga),(x,on),(sil(1),off),(sil(.5),desl),(y,on),(sil(1.2),off)],86); print('   ',R); ok(R==['laser'],'segurar para falar: também respeita')
print('ERROS'); m.MODEL=pathlib.Path('/nao/existe'); R,P=roda([(sil(.1),lambda:0)],F) if 0 else (None,None)
SD.FIM=threading.Event(); EV.clear(); r=m.voice_worker(base64.b64encode(b'{"phrases":["laser"]}').decode()); ok(r==1 and any(e[1][0]=='voice_error' and 'Modelo ausente' in e[1][1] for e in EV),'modelo ausente: avisa')
print('TOTAL',N); sys.stdout.flush(); os._exit(0)
