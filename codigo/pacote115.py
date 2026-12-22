import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.15'
shutil.copytree('/home/claude/v114/saida/Helldivers OP v1.14',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar115.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v115.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.14')==1
    s=s.replace('HELLDIVERS OP 1.14','HELLDIVERS OP 1.15')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nCHEGADA E ZERAR RECARGAS (aba Configurações, quadro RECARGA)\nA contagem agora tem duas fases: primeiro a chegada (↓ em azul), que soma os Segundos até lançar a estratégia (padrão 2) com o tempo de chegada de cada uma (por exemplo, 7,75 s para armas de suporte e 8 s para o Reabastecimento, menos com os módulos que fazem descer na hora); depois a recarga (⏱ em laranja). Águias contam o intervalo direto. Para zerar todas as contagens (no fim da partida, por exemplo), fale o comando configurado (padrão: zerar recarga) ou use o botão Zerar recargas agora. Use palavras comuns em português no comando: algumas, como resetar, o modelo de voz não conhece.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
