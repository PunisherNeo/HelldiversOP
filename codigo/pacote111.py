import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.11'
shutil.copytree('/home/claude/v110/saida/Helldivers OP v1.10',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar111.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v111.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.10')==1
    s=s.replace('HELLDIVERS OP 1.10','HELLDIVERS OP 1.11')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nMÓDULOS DA NAVE (aba Nave)\nOs 30 módulos da Super Destroyer, em 6 seções de 5 níveis, com custo e efeito. Clique num nível para marcar que já comprou até ele; clique de novo para desmarcar. O jogo não informa isso ao programa, então a marcação é manual e fica salva. Em cima aparece quanto falta para completar. Se preencher Tenho agora, os próximos módulos que dá para comprar ficam em verde. A estrela marca os módulos que melhoram as estratégias das linhas 4 a 10 do perfil atual. Passe o mouse num módulo para ver o nome em inglês. A aba Ações personalizadas passou a se chamar Ações.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
