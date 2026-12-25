import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.20'
shutil.copytree('/home/claude/v119/saida/Helldivers OP v1.19',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar120.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v120.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
os.makedirs(D+'/_internal/sons',exist_ok=True); shutil.copy2('/home/claude/som/identificado.mp3',D+'/_internal/sons/identificado.mp3'); shutil.copy2('/home/claude/som/recarga_pronta.mp3',D+'/_internal/sons/recarga_pronta.mp3')
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.19')==1
    s=s.replace('HELLDIVERS OP 1.19','HELLDIVERS OP 1.20')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nSILENCIAR A VOZ (aba Voz)\nPara conversar sem disparar comandos: um toque em Ctrl+F9 e o programa para de reconhecer; outro toque e ele volta. Toca um bipe descendo ao silenciar e subindo ao voltar (dá para desligar), e o overlay mostra VOZ MUDA. Os atalhos continuam funcionando. A tecla vale com os atalhos e a voz ativos, com ou sem o Shift, e pode ser trocada com os atalhos pausados; Apagar deixa sem tecla. Se a tecla já estiver em uso por outro programa, os atalhos ativam normalmente e o rodapé avisa.\n\nESTRATÉGIA PRONTA E PARTIDA NOVA\nQuando a recarga termina, a linha da estratégia pisca em verde no overlay por 5 segundos e mostra pronta. Para desligar, use Piscar ao ficar pronta, na aba Overlay. Ao confirmar uma captura de equipamento, as recargas da partida anterior são zeradas; para desligar, use Zerar recargas ao confirmar a captura, em Configurações, quadro RECARGA.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
