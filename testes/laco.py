from base_teste import *
import tempfile,re as _re
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'
if len(sys.argv)>2:  # versao antiga: aceita o nome da camada dela
    s=open('base_teste.py').read(); s=_re.sub(r'HelldiversOP_v\d+','HelldiversOP_'+sys.argv[2],s); exec(compile(s,'b','exec'))
m=abrir(EXE,tempfile.mkdtemp()); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1
    if len(sys.argv)<=2: assert c,t
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); T=[0]; PX=os.environ.get('PX')
r.bind_all('<Configure>',lambda e:T.__setitem__(0,T[0]+1),add='+')
def assenta(lim=.9):
    """processa eventos ate a tela parar de se redimensionar; devolve False se ela nunca para"""
    fim=time.time()+lim; ult=T[0]; quieto=time.time()
    while time.time()<fim:
        if not r.tk.dooneevent(2): time.sleep(.004)
        if T[0]!=ult: ult=T[0]; quieto=time.time()
        elif time.time()-quieto>.06: return True
    return False
textos=['Você está na versão mais recente.','Versão 2.0 disponível. Clique em Instalar versão 2.0 para ver as novidades.','Falha ao verificar: sem conexão com a internet ou o GitHub não respondeu. O programa tenta de novo em 3 horas.']
for pg,nome in m.UI_PAGES:
    if PX and pg!='config': continue
    a.show_page(pg); presos=[]; n=0
    for alt in ((650,) if PX else (560,650,820)):
        for lar in (range(975,1065) if PX and pg=='config' else range(960,1400,11 if pg in('config','voz') else 40)):
            for t in (textos if pg=='config' else textos[1:2]):
                a.ui_update_state.set(t); a.status.config(text=t); a.voice_status.config(text=t); r.geometry('%dx%d'%(lar,alt)); n+=1
                if not assenta(): presos.append((lar,alt)); break
        if len(presos)>12: break
    ok(not presos,f'{nome}: {n} tamanhos e textos, tela sempre assenta'+(f' — PRESA em {len(presos)}: {presos[:6]}' if presos else ''))
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
