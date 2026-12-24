import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.19'
shutil.copytree('/home/claude/v118/saida/Helldivers OP v1.18',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar119.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v119.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.18')==1
    s=s.replace('HELLDIVERS OP 1.18','HELLDIVERS OP 1.19')
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
