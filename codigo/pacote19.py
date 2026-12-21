import shutil,subprocess,os
O='/home/claude/hd_projeto/Helldivers OP 1.0'; D='saida/Helldivers OP v1.9'
shutil.copytree('/home/claude/v18/saida/Helldivers OP v1.8',D,ignore=shutil.ignore_patterns('*.exe'))
subprocess.run(['python3.12','gerar19.py',O+'/Helldivers OP.exe',D+'/Helldivers OP.exe','HelldiversOP_v19.py'],check=True,env=dict(os.environ,PYTHONPATH='lib'))
for n in('MANUAL.txt','AVISOS_DE_USO.txt'):
    b=open(D+'/'+n,'rb').read(); s=b.decode('utf-8').replace('\r\n','\n'); assert s.count('HELLDIVERS OP 1.8')==1
    s=s.replace('HELLDIVERS OP 1.8','HELLDIVERS OP 1.9')
    if n=='MANUAL.txt':
        a='\nCADASTRAR UMA ESTRATÉGIA NOVA'; assert s.count(a)==1
        s=s.replace(a,'\nATUALIZAÇÕES (aba Configurações)\nO programa consulta github.com/PunisherNeo/HelldiversOP 1 minuto depois de abrir e depois a cada 3 horas (dá para desligar). Se houver versão nova, avisa no rodapé, sem abrir janelas durante o jogo. Clique no aviso ou em Instalar versão para ver as novidades e escolher Atualizar agora: o programa baixa a versão nova, confere o arquivo, fecha, troca os arquivos da pasta e abre de novo sozinho. Se algo falhar, a versão anterior volta inteira. Perfis, estratégias cadastradas e licença são mantidos. O nome do executável não muda, então atalhos continuam funcionando. Não funciona se a pasta do programa estiver em Arquivos de Programas; nesse caso, mova a pasta para outro lugar. Registro em atualizacao.log, na pasta de configurações.\n'+a)
    open(D+'/'+n,'wb').write(s.replace('\n','\r\n' if b'\r\n' in b else '\n').encode())
