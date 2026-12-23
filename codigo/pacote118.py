import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.18'
shutil.copytree('/home/claude/v117/saida/Helldivers OP v1.17',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar118.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v118.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.17')==1
    s=s.replace('HELLDIVERS OP 1.17','HELLDIVERS OP 1.18')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nRECONHECIMENTO DE VOZ\nO programa espera você terminar de falar, ajusta o volume sozinho e só aceita o comando se ele ganhar das palavras comuns de conversa. Fale o comando isolado, com uma pausa curta antes e depois. A Confiança mínima controla o equilíbrio: suba para 65 ou 70 se comandos dispararem durante uma conversa; desça para 45 ou 50 se o programa ignorar você. Segurar uma tecla para falar é o modo mais preciso; nele o microfone fica aberto, mas fora da tecla nada é reconhecido, e só o último 0,3 segundo fica guardado para não cortar o começo da palavra. Se um comando usar uma palavra sem nenhum som conhecido pelo modelo, o aviso aparece ao lado do nome do microfone.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
