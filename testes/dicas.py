from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; SO_VER=len(sys.argv)>2; m=abrir(EXE,tempfile.mkdtemp()); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c or SO_VER,t
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); r.geometry('1000x650+0+0'); pausa(r,.6)
def dicas():
    z=[]
    def anda(w):
        for c in w.winfo_children():
            if isinstance(c,tk.Toplevel) and c.winfo_viewable() and c.overrideredirect() and c.winfo_children() and isinstance(c.winfo_children()[0],tk.Label): z.append(c)
            anda(c)
    anda(r); return z
def mouse(w,dx=5,dy=5): r.event_generate('<Motion>',warp=True,x=w.winfo_rootx()-r.winfo_rootx()+dx,y=w.winfo_rooty()-r.winfo_rooty()+dy)
def fora(): r.event_generate('<Motion>',warp=True,x=300,y=2); pausa(r,.3)
a.show_page('nave'); pausa(r,.4); R=a.ui_ship_rows['admin']; line,mark,text,first,titulo,star,efeito,custo=R[1]['widgets']
fora(); mouse(efeito); pausa(r,.8); ok(len(dicas())==1,f'entrar direto no texto de um módulo: {len(dicas())} dica(s)')
if SO_VER: os._exit(0)
foto('/tmp/dica.png'); w=dicas()[0]; ok(w.winfo_rooty()>=line.winfo_rooty()+line.winfo_height(),'abre abaixo do módulo, sem cobrir o texto dele')
mouse(titulo); pausa(r,.2); ok(dicas()==[w],'andar entre os textos do mesmo módulo: a dica continua')
mouse(R[2]['widgets'][6]); pausa(r,.8); d=dicas(); ok(len(d)==1 and 'Hand Carts' in d[0].winfo_children()[0].cget('text'),'passar para outro módulo: troca a dica')
fora(); ok(not dicas(),'sair: a dica fecha')
mouse(efeito); pausa(r,.8); r.update(); efeito.event_generate('<ButtonPress-1>'); pausa(r,.2); ok(not dicas() and m.ui_ship_levels(a.cfg)['admin']==2,'clicar: fecha a dica e marca o módulo')
# varre todas as abas passando o mouse em tudo
pior=0; vistos=0
for pg,_ in m.UI_PAGES:
    a.show_page(pg); pausa(r,.3); todos=[]
    def junta(w):
        for c in w.winfo_children():
            if isinstance(c,tk.Toplevel): continue
            if c.winfo_viewable() and 0<=c.winfo_rootx()<1000 and 60<=c.winfo_rooty()<640: todos.append(c)
            junta(c)
    junta(r)
    for c in todos:
        if not c.bind('<Enter>'): continue
        fora_=r.event_generate('<Motion>',warp=True,x=300,y=2); r.update(); mouse(c,3,3); pausa(r,.5); n=len(dicas()); pior=max(pior,n); vistos+=n>0
ok(pior==1,f'todas as abas: {vistos} dicas abertas uma a uma, nunca mais de {pior} ao mesmo tempo')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
