from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); r.geometry('1000x650+0+0'); pausa(r,.6)
ok(len(m.UI_SHIP)==6 and m.UI_SHIP_TOTAL==30 and all(len(x[2])==5 for x in m.UI_SHIP),'6 seções x 5 níveis = 30 módulos')
ok(m.ui_ship_missing({k:0 for k,_,_ in m.UI_SHIP})==[3830,2920,305,335000],'total confere com a wiki: 3.830 / 2.920 / 305 / 335.000')
r.update(); ok(r.winfo_reqwidth()<=1000,f'as 7 abas cabem: largura mínima {r.winfo_reqwidth()} px')
a.show_page('nave'); pausa(r,.5)
ok(a.ui_ship_count.cget('text')=='0 de 30 módulos comprados','começa zerado')
a.ui_ship_click('hangar',3); pausa(r,.1); L=m.ui_ship_levels(a.cfg); ok(L['hangar']==3,'clicar no nível 3 marca 1, 2 e 3')
R=a.ui_ship_rows['hangar']; ok([x['mark'].cget('text') for x in R]==['✔','✔','✔','➜','·'],'comprados, próximo e bloqueados')
a.ui_ship_click('hangar',2); ok(m.ui_ship_levels(a.cfg)['hangar']==1,'clicar num nível já marcado desmarca dele para cima')
a.ui_ship_click('hangar',1); ok(m.ui_ship_levels(a.cfg)['hangar']==0,'e dá para zerar')
a.ui_ship_click('orbital',5); a.ui_ship_click('admin',2)
ok(a.ui_ship_count.cget('text')=='7 de 30 módulos comprados' and a.ui_ship_bar['value']==7,'contador e barra')
mis=m.ui_ship_missing(m.ui_ship_levels(a.cfg)); ok(mis==[3830-710-140,2920-490-40,305-45,335000-60000],'falta recalculada'); vis=lambda cs:[c.cget('text').strip() for c in cs if c.winfo_manager()]
ok(vis(a.ui_ship_missing_cells)==[m.ui_money(v) for v in mis],'falta com ícones: '+str(vis(a.ui_ship_missing_cells)))
R=a.ui_ship_rows['admin']; ok(vis(R[2]['cells'])==['80','60','5'] and vis(R[0]['cells'])==[] and R[0]['cost'].cget('text')=='Comprado' and vis(R[3]['cells'])==['150','150','15','20.000'],'custo com ícones; comprado não mostra custo')
ok(str(R[2]['cells'][0].cget('image'))!=str(R[3]['cells'][0].cget('image')),'próximo aceso, bloqueado apagado')
R[2]['cells'][1].event_generate('<Button-1>'); pausa(r,.1); ok(m.ui_ship_levels(a.cfg)['admin']==3,'clicar no ícone também marca'); a.ui_ship_click('admin',3)
D=lambda:json.loads(m.CONFIG.read_text('utf-8')); ok(D()['ship_levels']['orbital']==5,'fica salvo')
for i,v in enumerate((100,50,0,0)): a.ui_ship_have[i].set(v)
a.ui_ship_have_changed(); R=a.ui_ship_rows
ok('dá para comprar' in R['hangar'][0]['cost'].cget('text'),'com 100 comuns: Cabine (80 comuns) dá para comprar')
ok('dá para comprar' not in R['admin'][2]['cost'].cget('text'),'Carrinhos de Mão (precisa de Super) não dá')
ok(D()['ship_have']==[100,50,0,0],'o que tenho fica salvo')
for i in range(4): a.ui_ship_have[i].set(0)
a.ui_ship_have_changed(); ok(not any('dá para comprar' in x['cost'].cget('text') for rows in R.values() for x in rows),'sem preencher: não sugere compra')
# perfil
for i in range(3,10): a.rows[i][1].set(m.CATALOG[0][0]); a.choose(i)
a.rows[3][1].set('Águia | Metralhamento da Águia'); a.choose(3); a.rows[4][1].set('Sentinela | A/AC-8 Canhão automático sentinela'); a.choose(4); r.update()
a.show_page('ops'); a.show_page('nave'); pausa(r,.2)
st=lambda k:[x['star'].cget('text')!='' for x in R[k]]
ok(all(st('hangar')) and all(st('robotica')) and not any(st('orbital')),'Águia e Sentinela no perfil: estrelas no Hangar e na Robótica, não nos Orbitais')
ok(st('engenharia')==[True,True,False,False,False] and st('ponte')==[False,False,False,False,True],'Engenharia só nos níveis de sentinela; Estímulo de Moral vale para todos')
ok('★' in a.ui_ship_heads['hangar'].cget('text') and '★' not in a.ui_ship_heads['orbital'].cget('text'),'cabeçalho da seção marca o que serve ao perfil')
a.ui_ship_click('ponte',5); 
m2=abrir(EXE,cfg); ok(m.ui_ship_levels(m2.load_config())=={'admin':2,'orbital':5,'hangar':0,'ponte':5,'engenharia':0,'robotica':0},'ao reabrir, continua tudo marcado')
a.ui_ship_click('hangar',2); pausa(r,.3); foto('/tmp/nave_1000.png')
r.geometry('%dx560+0+0'%r.winfo_reqwidth()); pausa(r,.5); foto('/tmp/nave_min.png')
r.geometry('1400x820+0+0'); pausa(r,.5); foto('/tmp/nave_grande.png')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
