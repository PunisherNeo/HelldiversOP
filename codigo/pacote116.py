import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.16'
shutil.copytree('/home/claude/v115/saida/Helldivers OP v1.15',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar116.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v116.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.15')==1
    s=s.replace('HELLDIVERS OP 1.15','HELLDIVERS OP 1.16')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nÁGUIAS E CONTADOR ATRASADO\nQuando todas as Águias das linhas 4 a 7 ficam sem uso, o rearme começa a contar sozinho, como no jogo. Durante o rearme, todas as Águias mostram o tempo dele. Se você chamar de novo uma estratégia faltando pouco para o fim da contagem (15 segundos ou 15% do tempo), o programa entende que o jogo já liberou e começa uma contagem nova. A dica da coluna RECARGA avisa quais módulos que reduzem o tempo não estão marcados na aba Nave.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
