import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.14'
shutil.copytree('/home/claude/v113/saida/Helldivers OP v1.13',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar114.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v114.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.13')==1
    s=s.replace('HELLDIVERS OP 1.13','HELLDIVERS OP 1.14')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nCONTAGEM DA RECARGA\nQuando uma estratégia termina de ser enviada, pela voz ou pelo atalho, a coluna RECARGA e o overlay mostram a contagem (⏱) com os módulos da aba Nave. Se a sequência for cancelada, não conta; enviar de novo durante a contagem não reinicia. Clique no tempo da coluna para zerar. Águias: cada envio gasta um uso e conta o intervalo; sem usos aparece rearmar, e o Rearmar Águia conta o rearme e devolve os usos. A contagem começa no envio das setas: se você demorar para lançar a estratégia no jogo, ela termina um pouco antes. Na aba Voz, Tocar som quando a recarga terminar liga o aviso, com volume e botão Testar.\n\nOVERLAY SÓ COM AS 4 EQUIPADAS\nNa aba Overlay, desligue Linhas 8 a 10 em Informações exibidas para mostrar só as linhas 4 a 7 (e o Rearmar Águia, se houver Águia nelas).\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
