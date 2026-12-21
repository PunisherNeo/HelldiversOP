import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.10'
shutil.copytree('/home/claude/v19/saida/Helldivers OP v1.9',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar110.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v110.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.9')==1
    s=s.replace('HELLDIVERS OP 1.9','HELLDIVERS OP 1.10')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nSOM DA CONFIRMAÇÃO AUTOMÁTICA (aba Voz)\nQuando a captura é aplicada sozinha, toca um aviso. Tocar som na confirmação automática liga e desliga; o volume e o botão Testar ficam logo abaixo. Quando a janela de conferência aparece, não toca.\n\nPAINEL LADO A LADO (aba Overlay)\nEm Aparência, Disposição: Vertical deixa as estratégias uma embaixo da outra; Horizontal, lado a lado. Ao escolher Horizontal, o painel vai para o topo da tela, no meio; o botão Topo faz o mesmo. Se não couber na largura do jogo, ele diminui sozinho.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
