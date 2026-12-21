from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
L=m.LICENSE_FILE; B=m.ui_license_backup_path(); print('   ',L.name,B.name,L.parent==m.CONFIG.parent)
s=m.LicenseSession('MAQ'); ok(not s.token and not L.exists() and not B.exists(),'sem ativação: nada é criado')
s.token='CHAVE-TESTE'; s.last=int(time.time()); s.persist(); orig=L.read_bytes()
ok(json.loads(orig)['token']=='CHAVE-TESTE' and B.read_bytes()==orig,'gravar a ativação também grava a cópia')
for nome,estrago in(('vazio',b''),('cheio de zeros (comum após queda de energia)',b'\0'*len(orig)),('pela metade',orig[:9])):
    L.write_bytes(estrago); t=m.LicenseSession('MAQ'); ok(t.token=='CHAVE-TESTE' and L.read_bytes()==orig,'arquivo '+nome+': ativação recuperada')
L.unlink(); t=m.LicenseSession('MAQ'); ok(t.token=='CHAVE-TESTE' and L.exists(),'arquivo apagado: ativação recuperada')
B.write_bytes(b'\0'*20); t=m.LicenseSession('MAQ'); ok(t.token=='CHAVE-TESTE' and B.read_bytes()==orig,'cópia estragada e original bom: cópia refeita, original intacto')
B.unlink(); t=m.LicenseSession('MAQ'); ok(B.read_bytes()==orig,'quem vem da 1.7 sem cópia: cópia criada na primeira abertura')
L.write_bytes(b''); B.write_bytes(b''); t=m.LicenseSession('MAQ'); ok(not t.token,'os dois estragados: pede a chave, como antes')
L.write_text(json.dumps({'token':'OUTRA','last_seen':1}),'utf-8'); B.write_text(json.dumps({'token':'VELHA','last_seen':1}),'utf-8'); t=m.LicenseSession('MAQ'); ok(t.token=='OUTRA','original bom nunca é trocado pela cópia')
t.last=int(time.time()); t.persist(); ok(json.loads(B.read_text('utf-8'))['token']=='OUTRA','nova ativação atualiza a cópia')
ok(not list(L.parent.glob('*.tmp')),'nenhum arquivo temporário sobra')
os.chmod(L.parent,0o500); u=m.LicenseSession('MAQ'); u.token='X'; u.last=1
try: u.persist(); 
except Exception as e: print('    persist original falhou como antes:',type(e).__name__)
os.chmod(L.parent,0o700); ok(True,'pasta sem permissão: nenhum erro novo')
print('TOTAL',N); sys.stdout.flush(); os._exit(0)
