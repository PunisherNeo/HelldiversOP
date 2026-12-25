from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
m.send_key=lambda *a,**k:None; m.down=lambda k:False
print('TEMPOS DE CHEGADA')
Z={'admin':0,'orbital':0,'hangar':0,'ponte':0,'engenharia':0,'robotica':0}; T={k:5 for k in Z}
c=m.ui_callin
casos=[('Suporte | MG-43 Metralhadora',7.75,4.75),('Suporte | EAT-17 Antitanque descartável',6.75,3.75),('Orbital | Ataque orbital de precisão',4.45,3.45),
 ('Orbital | Ataque orbital de canhão eletromagnético',0,0),('Sentinela | A/MG-43 Metralhadora sentinela',7.75,4.75),('Defesa | MD-6 Campo minado antipessoal',7.75,4.75),
 ('Defesa | MD-8 Minas de gás',3,0),('Suporte | MS-11 Silo individual',7.75,4.75),('Suporte | B/MD Pacote de C4',9.75,4.75),('Suporte | CQC-1 Bandeira Única e Verdadeira',9.75,4.75),('Mochila | SH-20 Mochila de escudo balístico',9.75,9.75),('Veículo | EXO-45 Exotraje Patriota',10.5,10.5),('Geral | Reabastecimento',8,8)]
for n,a_,b_ in casos: ok(abs(c(n,Z)-a_)<1e-9 and abs(c(n,T)-b_)<1e-9,f'{n.split(" | ")[1]}: {a_} s, com módulos {b_} s')
ok(c('Águia | Metralhamento da Águia',Z) is None and c(m.UI_REARM,Z) is None,'Águias e rearme sem fase de chegada')
sem=[n for n in m.CATALOG_MAP if m.ui_cooldown(n,{}) and 'uses' not in m.ui_cooldown(n,{}) and n!=m.UI_REARM and c(n,{}) is None]; ok(not sem,'toda estratégia com recarga tem tempo de chegada '+str(sem))
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); r.geometry('1000x650+0+0'); pausa(r,.6)
for i in range(3,10): a.rows[i][1].set(m.CATALOG[0][0]); a.choose(i)
for i,n in ((3,'Suporte | MG-43 Metralhadora'),(4,'Águia | Metralhamento da Águia'),(5,'Orbital | Ataque orbital de precisão')): a.rows[i][1].set(n); a.choose(i)
r.update(); C=a.ui_cool_cells
def envia(i): m.execute(dict(a.slots[i],index=i,interval=1),True,threading.Event(),lambda x:None,0); pausa(r,.4)
print('CONTAGEM EM DUAS FASES')
ok(a.throw_seconds.get()==2,'padrão: 2 s até lançar')
envia(3); ok(C[3].cget('text')=='↓\u00a00:10' and C[3].cget('fg')=='#6cb8ff','MG-43: chegando em 10 s (2 + 7,75) em azul')
t=a.ui_timers['Suporte | MG-43 Metralhadora']; ok(abs((t['end']-t['start'])-480)<1e-6,'recarga de 480 s começa depois da chegada')
t['start']=time.monotonic(); t['end']=t['start']+480; pausa(r,.4); ok(C[3].cget('text')=='8:00' and C[3].cget('fg')=='#ff9b3d','depois da chegada: 8:00')
a.throw_seconds.set(0); a.ui_reset_changed(); a.ui_ship_click('ponte',1); envia(5); ok(C[5].cget('text')=='↓\u00a00:04','Precisão sem tempo de lançar e com o módulo: chega em 3,45 s')
envia(4); ok(C[4].cget('fg')=='#ff9b3d','Águia conta o intervalo direto')
ok(json.loads(m.CONFIG.read_text('utf-8'))['throw_seconds']==0,'tempo até lançar salvo')
print('ZERAR')
mp=m.overlay_voice_mapping(True,True,'painel'); ok(mp.get('zerar recarga')==-3 and mp.get('painel')==m.OVERLAY_VOICE_ID,'comando "zerar recarga" entra na lista da voz')
a.run_macro(-3,False); pausa(r,.3); ok(not a.ui_timers and not a.ui_eagle_left and 'zeradas por voz' in a.status.var.get(),'falar o comando zera todas as contagens')
ok(C[3].cget('text')=='480 s','coluna volta ao normal')
RM=[]; orig=m.ui_original_run_macro; m.ui_original_run_macro=lambda s,i,k,*x,**y: RM.append(i); a.run_macro(3,False); m.ui_original_run_macro=orig; ok(RM==[3],'outros comandos seguem normais')
envia(3); a.reset_phrase.set('fim de partida'); a.ui_reset_changed(); mp=m.overlay_voice_mapping(True,True,'painel'); ok('fim de partida' in mp and 'zerar recarga' not in mp,'comando configurável')
ok(json.loads(m.CONFIG.read_text('utf-8'))['reset_voice_phrase']=='fim de partida','comando salvo')
a.reset_voice_enabled.set(False); a.ui_reset_changed(); ok(m.UI_RESET_ID not in m.overlay_voice_mapping(True,True,'painel').values(),'desligado: não entra na voz')
ok(not m.overlay_voice_mapping(False,True,'painel'),'voz desligada: nenhuma frase')
a.reset_voice_enabled.set(True); a.ui_reset_changed()
msg=m.duplicate_voice_message('fim de partida',3,m.UI_RESET_ID); ok('zerar recargas (comando configurado)' in msg,'frase repetida explica: '+msg.split(chr(10))[2])
a.show_page('config'); pausa(r,.4)
def achar(w,t):
    for c_ in w.winfo_children():
        if c_.__class__.__name__=='UiButton' and getattr(c_,'text','')==t: return c_
        z=achar(c_,t)
        if z: return z
b=achar(r,'Zerar recargas agora'); ok(b is not None,'botão Zerar recargas agora na aba Configurações'); a.ui_timers_reset(); pausa(r,.2); ok(not a.ui_timers,'botão zera')
foto('/tmp/cfg115.png')
m2=abrir(EXE,cfg); c2=m2.load_config(); ok(c2['reset_voice_phrase']=='fim de partida' and c2['throw_seconds']==0,'ao reabrir, mantém as opções')
print('SILO')
U=dict(admin=5,orbital=4,hangar=4,ponte=5,engenharia=3,robotica=3); q=m.ui_cooldown('Suporte | MS-11 Silo individual',U); ok(abs(q['now']-153.9)<1e-9 and len(q['cuts'])==2,'Silo com a nave do usuário: 153,9 s, os dois módulos entram')
q=m.ui_cooldown_tip('x',None) and m.ui_cooldown_tip('Suporte | MS-11 Silo individual',m.ui_cooldown('Suporte | MS-11 Silo individual',Z)); print('    '+q.replace(chr(10),' | ')); ok('Não marcado na aba Nave: Sistematização Salvatempo −10%, Estímulo de Moral −5%' in q,'dica avisa módulos não marcados')
a.ui_ship_click('admin',5); a.profile_apply(a.cfg['profile']); ok(m.ui_ship_levels(a.cfg)['admin']==5,'trocar de perfil não perde os módulos')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
