import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.21'
shutil.copytree('/home/claude/v120/saida/Helldivers OP v1.20',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar121.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v121.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.20')==1
    s=s.replace('HELLDIVERS OP 1.20','HELLDIVERS OP 1.21')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nACERTAR A RECARGA PELA TELA DO JOGO (aba Configurações, quadro RECARGA)\nCom o menu de estratégias aberto (Ctrl), o jogo mostra o tempo real de cada recarga, como T-06:41. O programa lê esse tempo e acerta a contagem do overlay. Vale para modificadores de missão que mudam a recarga e para estratégias que você chamou à mão. Se o jogo já mostra a estratégia pronta, a contagem que sobrou é encerrada. O acerto só acontece depois de duas leituras seguidas que batem com o relógio, então deixe o menu aberto por cerca de 1 segundo. O programa copia só o canto superior esquerdo da tela do jogo, com os atalhos ativos e o jogo em primeiro plano; nada é salvo nem enviado, e a memória do jogo não é lida. Para ler melhor, deixe a opacidade do fundo do HUD em Alta e a curva do HUD em 0, e não deixe o overlay em cima do menu. Em resoluções abaixo de 900 linhas, a leitura costuma falhar e a contagem segue como antes. Se a estratégia foi cadastrada por você, a imagem dela é usada para reconhecê-la.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
