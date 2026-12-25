import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.23'
shutil.copytree('/home/claude/v122/saida/Helldivers OP v1.22',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar123.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v123.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.22')==1
    s=s.replace('HELLDIVERS OP 1.22','HELLDIVERS OP 1.23')
    if n=='MANUAL.txt':
        a='Para desligar, use Piscar ao ficar pronta, na aba Overlay.'; assert s.count(a)==1
        s=s.replace(a,a+' Com o overlay desligado, ele aparece sozinho nessa hora, pisca e some depois de 5 segundos; vale para as estratégias que o overlay mostra. Para desligar isso, use Mostrar o overlay quando uma recarga terminar, em Configurações, quadro RECARGA.')
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
