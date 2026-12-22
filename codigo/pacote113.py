import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.13'
shutil.copytree('/home/claude/v112/saida/Helldivers OP v1.12',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar113.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v113.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.12')==1
    s=s.replace('HELLDIVERS OP 1.12','HELLDIVERS OP 1.13')
    if n=='MANUAL.txt':
        a='Passe o mouse num módulo para ver o nome em inglês.'; assert s.count(a)==1
        s=s.replace(a,'Os nomes são os do jogo em português; passe o mouse num módulo para ver o nome em inglês.')
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
