from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
nomes=set(m.CATALOG_MAP); falta=[n for n in list(m.UI_COOLDOWN)+list(m.UI_EAGLE_USES) if n not in nomes]; ok(not falta,'todos os nomes da tabela existem no catálogo '+str(falta))
sem=[n for n in nomes if n.split(' | ')[0] not in('Missão','Evento') and n not in(m.CATALOG[0][0],'Geral | Reforço','Geral | Farol S.O.S.') and m.ui_cooldown(n,{})is None]
ok(not sem,'toda estratégia com recarga tem tempo '+str(sem))
ok(sum(1 for n in nomes if m.ui_cooldown(n,{}))==97,'97 estratégias com tempo')
Z={k:0 for k,_,_ in m.UI_SHIP}; T={k:5 for k in Z}
c=lambda n,l: m.ui_cooldown(n,l)['now']
ok(c('Suporte | MG-43 Metralhadora',Z)==480 and abs(c('Suporte | MG-43 Metralhadora',T)-410.4)<1e-9,'MG-43: 480 → 410,4 s com tudo (igual à wiki)')
ok(abs(c('Orbital | Ataque orbital de precisão',T)-68.4)<1e-9,'Precisão: 80 → 68,4 s (wiki)')
ok(abs(c('Sentinela | A/MG-43 Metralhadora sentinela',T)-76.95)<1e-9,'Metralhadora sentinela: 90 → 76,95 s (wiki)')
ok(abs(c('Defesa | MD-6 Campo minado antipessoal',T)-102.6)<1e-9,'Campo minado: 120 → 102,6 s (wiki)')
ok(abs(c('Mochila | AX/FLAM-75 Cão de Guarda Hot Dog',T)-410.4)<1e-9,'Hot Dog: 480 → 410,4 s (wiki)')
ok(abs(c('Veículo | EXO-45 Exotraje Patriota',T)-399)<1e-9,'Exotraje: só o Estímulo de Moral, 420 → 399 s')
ok(abs(c('Geral | Reabastecimento',dict(Z,engenharia=1))-162)<1e-9,'Reabastecimento com Suplementação: 162 s')
r=m.ui_cooldown(m.UI_REARM,T); ok(r['now']==120 and abs(r['later']-108)<1e-9,'Rearme: 150 → 120 s, 108 s se rearmar antes (wiki)')
e=m.ui_cooldown('Águia | Metralhamento da Águia',T); ok(e['uses_now']==5 and abs(e['now']-6.75)<1e-9,'Metralhada: 5 usos, 6,75 s entre usos (wiki)')
ok(m.ui_cooldown('Suporte | MG-43 Metralhadora',dict(Z,admin=1))['now']==480,'nível 1 do Centro não reduz a recarga')
r_=tk.Tk(); er=[]; r_.report_callback_exception=lambda *e:er.append(e); a=m.App(r_); r_.geometry('1000x650+0+0'); pausa(r_,.6)
r_.update(); ok(r_.winfo_reqwidth()<=1000,'tabela com a coluna RECARGA cabe: largura mínima %d px'%r_.winfo_reqwidth())
for i in range(3,10): a.rows[i][1].set(m.CATALOG[0][0]); a.choose(i)
for i,n in ((3,'Suporte | MG-43 Metralhadora'),(4,'Águia | Metralhamento da Águia'),(5,'Orbital | Laser orbital')): a.rows[i][1].set(n); a.choose(i)
r_.update(); C=a.ui_cool_cells
ok(C[3].cget('text')=='480 s' and C[4].cget('text')=='4× 15 s' and C[5].cget('text')=='300 s' and C[0].cget('text')=='—' and C[2].cget('text')=='180 s','coluna sem módulos: 480 s, 4× 15 s, 300 s, Reforço —, Reabastecimento 180 s')
ok(C[10].cget('text')=='150 s' and a.slots[10]['strategy']==m.UI_REARM,'linha 11 do rearme mostra 150 s')
for k in Z: a.cfg.setdefault('ship_levels',{})
a.ui_ship_click('admin',2); a.ui_ship_click('ponte',5); a.ui_ship_click('hangar',3)
print('   ',[C[i].cget('text') for i in (3,4,10)],C[3].cget('fg'),m.GOLD,m.ui_ship_levels(a.cfg)); ok(C[3].cget('text')=='410 s' and C[3].cget('fg')==m.GOLD and C[4].cget('text')=='5× 6,8 s' and C[10].cget('text')=='120 s','marcar módulos na Nave atualiza a coluna na hora (410 s, 5× 6,8 s, 120 s)')
t=m.ui_cooldown_tip(C[3].ui_name,C[3].ui_info); print('    dica:',t.replace('\n',' | ')); ok('410,4 s' in t and 'Sistematização Salvatempo −10%' in t,'dica mostra base, tempo e módulos')
d=a.ui_module_effect('orbital',3); print('    nave:',d.replace('\n',' | ')); ok('Laser orbital: 285 s → 256,5 s' in d,'dica do módulo na Nave mostra o ganho no perfil')
d=a.ui_module_effect('robotica',1); ok('Não muda' in d,'módulo sem efeito no perfil avisa')
a.show_page('overlay'); pausa(r_,.4); a.ui_style['cooldown'].set(True); a.ui_overlay_changed(); pausa(r_,.6)
def todos(w):
    z=[w.cget('text')] if isinstance(w,tk.Label) else []
    for c_ in w.winfo_children(): z+=todos(c_)
    return z
txt=[x.replace('\u00a0',' ') for x in todos(a.ui_sample)]; ok(any('410 s' in x for x in txt),'painel com Recarga ligada mostra o tempo: '+str([x for x in txt if ' s' in x][:2]))
ok(m.load_config()['overlay_style']['cooldown'] is True,'opção salva')
a.show_page('ops'); pausa(r_,.4); foto('/tmp/rec_ops.png'); a.show_page('overlay'); pausa(r_,.4); foto('/tmp/rec_ov.png')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
