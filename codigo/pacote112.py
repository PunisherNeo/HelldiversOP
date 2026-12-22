import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.12'
shutil.copytree('/home/claude/v111/saida/Helldivers OP v1.11',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar112.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v112.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.11')==1
    s=s.replace('HELLDIVERS OP 1.11','HELLDIVERS OP 1.12')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nTEMPOS DE RECARGA\nA coluna RECARGA da aba Operações mostra o tempo de cada linha já com os módulos marcados na aba Nave; em dourado, quando algum módulo reduz o tempo. Para Águias, mostra os usos por rearme e o tempo entre usos; a linha do Rearmar Águia mostra o tempo de rearme. Passe o mouse para ver o tempo base e os módulos que contam. Na aba Nave, a dica de cada módulo diz quanto ele muda nas estratégias do perfil atual. No overlay, ligue Recarga em Informações exibidas para ver o tempo ao lado do nome. Os tempos vêm da wiki do jogo (dezembro de 2026); as reduções se multiplicam. Estratégias cadastradas por você aparecem sem tempo.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
