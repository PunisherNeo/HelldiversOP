from base_teste import *
import tempfile,hashlib,zipfile,http.server,shutil,urllib.request
from pathlib import Path
PY=sys.executable; EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
W=Path(tempfile.mkdtemp())
# ---------- programa "instalado" e versão nova empacotada
def programa(pasta,exe,versao):
    (pasta/'_internal').mkdir(parents=True); (pasta/'_internal'/'base_library.zip').write_text(versao); (pasta/'_internal'/('so_na_'+versao)).write_text('x')
    (pasta/exe).write_text('EXE '+versao); (pasta/'MANUAL.txt').write_text('manual '+versao)
programa(W/'meu programa','Helldivers OP v1.9.exe','1.9')
nova=W/'pac'/'Helldivers OP v2.0'; programa(nova,'Helldivers OP.exe','2.0')
z=W/'srv'/'Helldivers OP v2.0.zip'; z.parent.mkdir()
with zipfile.ZipFile(z,'w') as f:
    for p in nova.rglob('*'): f.write(p,p.relative_to(nova.parent))
h=hashlib.sha256(z.read_bytes()).hexdigest(); (W/'srv'/(z.name+'.sha256')).write_text(h+'  '+z.name)
# ---------- GitHub falso
REL={}; MODO={'api':200}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path=='/latest':
            if MODO['api']!=200: s.send_response(MODO['api']); s.end_headers(); return
            b=json.dumps(REL).encode()
        else: b=(W/'srv'/urllib.request.unquote(s.path[1:])).read_bytes()
        s.send_response(200); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U='http://127.0.0.1:%d/'%srv.server_port
def release(tag,zipname=z.name,sha=True,notas='- Novidade A\n- Novidade B'):
    a=[{'name':zipname,'size':z.stat().st_size,'browser_download_url':U+urllib.request.quote(zipname)}]
    if sha: a.append({'name':zipname+'.sha256','browser_download_url':U+urllib.request.quote(zipname+'.sha256')})
    REL.clear(); REL.update(tag_name=tag,body=notas,html_url='https://github.com/x/y/releases/tag/'+tag,assets=a)
cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk
m.UPDATE_API=U+'latest'; m.ui_https=lambda url,timeout=20:urllib.request.urlopen(url,timeout=timeout)
print('VERSÕES')
for a,b,r in(('v2.0','1.9',True),('v1.10','1.9',True),('1.9','1.9',False),('v1.9.0','1.9',False),('v1.8','1.9',False),('','1.9',False),('beta','1.9',False)):
    ok(m.ui_newer(a,b)==r,f'{a!r} mais nova que {b}: {r}')
print('CONSULTA')
release('v2.0'); i=m.ui_update_fetch(); ok(i['version']=='2.0' and i['zip'] and i['sha'] and 'Novidade A' in i['notes'],'lê versão, notas, zip e conferência')
release('v2.0',sha=False); ok(m.ui_update_fetch()['zip'] is None,'release sem .sha256 não é oferecida')
for cod,txt in((404,'Ainda não há'),(403,'limitou'),(500,'erro 500')):
    MODO['api']=cod
    try: m.ui_update_fetch(); ok(False,'')
    except RuntimeError as e: ok(txt in str(e),f'GitHub {cod}: "{e}"')
MODO['api']=200; old=m.UPDATE_API; m.UPDATE_API='http://127.0.0.1:1/x'
try: m.ui_update_fetch()
except RuntimeError as e: ok('Sem conexão' in str(e),'sem internet: '+str(e))
m.UPDATE_API=old
print('DOWNLOAD')
m.tempfile.tempdir=str(W/'tmp'); (W/'tmp').mkdir(); release('v2.0'); i=m.ui_update_fetch(); P=[]
exe=m.ui_update_download(i,lambda d,t:P.append((d,t)),threading.Event()); ok(exe.name=='Helldivers OP.exe' and (exe.parent/'_internal').is_dir() and P[-1][0]==P[-1][1],'baixa, confere e extrai; progresso chega a 100%')
(W/'srv'/(z.name+'.sha256')).write_text('0'*64)
try: m.ui_update_download(i,lambda *a:0,threading.Event()); ok(False,'')
except RuntimeError as e: ok('SHA-256' in str(e),'download diferente do publicado é recusado')
(W/'srv'/(z.name+'.sha256')).write_text(h); ev=threading.Event(); ev.set()
try: m.ui_update_download(i,lambda *a:0,ev); ok(False,'')
except InterruptedError: ok(True,'cancelar interrompe o download')
mal=W/'srv'/'mal.zip'
with zipfile.ZipFile(mal,'w') as f: f.writestr('../../fora.txt','x')
(W/'srv'/'mal.zip.sha256').write_text(hashlib.sha256(mal.read_bytes()).hexdigest()); release('v2.0','mal.zip'); i2=m.ui_update_fetch()
try: m.ui_update_download(i2,lambda *a:0,threading.Event()); ok(False,'')
except RuntimeError as e: ok('caminhos inválidos' in str(e) and not (W/'fora.txt').exists(),'zip com caminho para fora da pasta é recusado')
print('INSTALAÇÃO')
release('v2.0'); exe=m.ui_update_download(m.ui_update_fetch(),lambda *a:0,threading.Event())
alvo=W/'meu programa'/'Helldivers OP v1.9.exe'
def instala(antes=None):
    if antes: antes()
    sys.executable=str(exe); return m.ui_update_apply(alvo,999999)
e,err=instala(); D=W/'meu programa'; print('   ',err)
ok(err is None and alvo.read_text()=='EXE 2.0' and (D/'_internal'/'base_library.zip').read_text()=='2.0','instala na pasta: exe com o mesmo nome (atalhos continuam), _internal novo')
ok(not (D/'_internal'/'so_na_1.9').exists() and (D/'MANUAL.txt').read_text()=='manual 2.0' and not list(D.glob('*antigo*')),'nada da versão velha sobra')
real=shutil.copytree; shutil.rmtree(D); programa(D,'Helldivers OP v1.9.exe','1.9')
def quebra(*a,**k): real(*a,**k); raise OSError('disco cheio (simulado)')
m.shutil.copytree=quebra; e,err=instala(); m.shutil.copytree=real
ok(err and 'mantida' in err and alvo.read_text()=='EXE 1.9' and (D/'_internal'/'base_library.zip').read_text()=='1.9' and not list(D.glob('*antigo*')),'falha no meio: volta a versão anterior inteira')
rep=os.replace; T=[time.time()]
def preso(a,b):
    if time.time()-T[0]<2: raise PermissionError('em uso')
    return rep(a,b)
m.os.replace=preso; T[0]=time.time(); e,err=instala(); m.os.replace=rep; ok(err is None and alvo.read_text()=='EXE 2.0','arquivos presos por 2 s: espera e instala')
shutil.rmtree(D/'_internal'); e,err=instala(); ok(err and 'formato esperado' in err and alvo.exists(),'pasta que não é do programa: não mexe em nada')
print('MODO INSTALADOR (processo separado, como o exe novo faria)')
shutil.rmtree(D); programa(D,'Helldivers OP v1.9.exe','1.9'); dorme=subprocess.Popen(['sleep','1.5']); threading.Thread(target=dorme.wait,daemon=True).start()
cod=subprocess.run([PY,'-c',f'''
import sys; sys.path.insert(0,'.'); sys.argv=['x','--instalar-atualizacao',{str(alvo)!r},'{dorme.pid}']
from base_teste import *; import subprocess as S
S.Popen=lambda a,**k: open({str(W/'abriu')!r},'w').write(repr(a)) or 0
sys_exe={str(exe)!r}; sys.executable=sys_exe
abrir({EXE!r},{cfg!r})'''],env=dict(os.environ,DISPLAY=os.environ.get('DISPLAY',':0')),timeout=60).returncode
dorme.wait(); ok(cod==0 and alvo.read_text()=='EXE 2.0','instalador espera o programa fechar e instala (saída %s)'%cod)
ok(str(alvo) in (W/'abriu').read_text(),'e abre o programa instalado')
print('TELA')
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:MSG.append(a[1]))
MSG=[]; m.messagebox.askyesno=lambda *a,**k:False
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+0'); pausa(r,.5)
ok(a.update_auto.get() and a.ui_update_timer is not None,'verificação automática agendada ao abrir')
release('v1.9'); a.ui_update_check(manual=True); pausa(r,1.5); ok(MSG and 'mais recente' in MSG[-1] and a.ui_update_state.get()=='Em dia','botão: já está na mais recente')
ok(not a.ui_status['update'][0].master.winfo_ismapped(),'rodapé sem aviso')
release('v2.0'); MSG.clear(); a.ui_update_check(manual=False); pausa(r,1.5)
ok(not MSG and not [w for w in r.winfo_children() if isinstance(w,tk.Toplevel) and w.winfo_viewable()],'automática com novidade: nenhuma janela abre')
ok(a.ui_status['update'][0].master.winfo_ismapped() and '2.0' in a.ui_status['update'][1].cget('text') and '2.0' in a.status.var.get(),'aviso no rodapé e na mensagem')
ok(a.ui_update_timer is not None,'próxima verificação agendada (3 h)')
ok(json.loads(m.CONFIG.read_text('utf-8'))['update_last']>0,'guarda a hora da verificação')
a.show_page('config'); pausa(r,.4); foto('/tmp/upd_config.png')
a.ui_update_offer(); pausa(r,.4); foto('/tmp/upd_oferta.png'); w=[w for w in r.winfo_children() if isinstance(w,tk.Toplevel) and w.winfo_viewable()]; ok(w and 'VERSÃO 2.0' in str([c.cget('text') for c in w[-1].winfo_children() if isinstance(c,tk.Label)]),'janela da novidade abre ao clicar')
w[-1].destroy()
sys.frozen=True; sys.executable=str(alvo); shutil.rmtree(D); programa(D,'Helldivers OP v1.9.exe','1.9'); L=[]; fechou=[]
m.ui_start_detached=lambda args,cwd: L.append(args); a.close=lambda: fechou.append(1)
a.ui_update_install(); pausa(r,.15); foto('/tmp/upd_baixando.png'); pausa(r,2.5)
ok(L and L[0][1]=='--instalar-atualizacao' and Path(L[0][2])==alvo.resolve() and L[0][3]==os.getpid() and fechou,'Atualizar agora: baixa, abre o instalador e fecha o programa')
os.chmod(D,0o500); pass
a.update_auto.set(False); a.ui_update_auto_changed(); ok(a.ui_update_timer is None and json.loads(m.CONFIG.read_text('utf-8'))['update_auto'] is False,'desligar a automática cancela e fica salvo')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
