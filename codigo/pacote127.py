import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.27'
shutil.copytree('/home/claude/v126/saida/Helldivers OP v1.26',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar127.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v127.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/fontes',exist_ok=True); shutil.copy2('/home/claude/fontes/contador.ttf',D+'/_internal/fontes/contador.ttf'); shutil.copy2('/home/claude/fontes/OFL.txt',D+'/_internal/fontes/OFL.txt'); os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
subprocess.run(['python3','icones.py','icones' if os.path.isdir('icones') else '.',D+'/_internal/icones'],check=True)
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.26')==1
    s=s.replace('HELLDIVERS OP 1.26','HELLDIVERS OP 1.27')
    if n=='MANUAL.txt':
        a='CÓPIA DE SEGURANÇA DA ATIVAÇÃO\n'; assert s.count(a)==1
        s=s.replace(a,'UM PROGRAMA ABERTO POR VEZ\nSe você abrir o Helldivers OP com ele já aberto, não aparece outro: a janela que já estava aberta vem para a frente. No Gerenciador de Tarefas, um segundo processo Helldivers OP com a voz ativada é normal: é o reconhecimento de voz. Se o programa aberto estiver travado, aparece uma pergunta depois de 15 segundos.\n\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
