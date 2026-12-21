from base_teste import *
import tempfile,copy
from PIL import Image
cfgdir=tempfile.mkdtemp(); EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'
m=abrir(EXE,cfgdir); tk=m.tk; OK=[0]
def ok(c,t):
    assert c,'FALHOU: '+t
    OK[0]+=1; print('  ok',t)
disk=lambda:json.loads(m.CONFIG.read_text('utf-8'))
# servicos simulados: registrador de atalhos e processo de voz que podemos comandar
HK=[]; m.hotkey_loop=lambda slots,stop,ev:(HK.append((slots,stop,ev)),ev.put(('hot_ready',len(slots))))
PROCS=[]
class Proc:
    def __init__(s,args,**k): s.args=args; s.q=queue.Queue(); s.dead=False; PROCS.append(s); s.stdout=iter(s.q.get,None)
    def say(s,*v): s.q.put(json.dumps(list(v)))
    def poll(s): return 0 if s.dead else None
    def terminate(s): s.dead=True; s.q.put(None)
    kill=terminate
    def wait(s,timeout=None): return 0
m.subprocess=types.SimpleNamespace(Popen=Proc,PIPE=-1,DEVNULL=-3,TimeoutExpired=subprocess.TimeoutExpired,
  run=lambda *a,**k:types.SimpleNamespace(stdout=json.dumps([dict(name='Headset USB',host='WASAPI',index=3),dict(name='Webcam',host='MME',index=1)])))
SENT=[]; m.execute=lambda s,auto,cancel,notify,key:(SENT.append((s['index'],s['code'],s['interval'],auto)),notify('Enviado'))
m.execute_action=lambda s,cancel,notify,key:(SENT.append(('acao',s['output'],s['interval'])),notify('Ação enviada'))
MB=[]; ANS=[]
for f in('showinfo','showwarning','showerror'): setattr(m.messagebox,f,lambda *a,f=f,**k:MB.append((f,a[0],a[1])))
for f in('askyesno','askyesnocancel'): setattr(m.messagebox,f,lambda *a,f=f,**k:(MB.append((f,a[0],a[1])),ANS.pop(0))[1])
er=[]
def app(kind='lifetime'):
    global r,a
    r=tk.Tk(); a=m.App(r); a.license_session=licenca(m,kind); r.deiconify()
    cb=r.report_callback_exception; r.report_callback_exception=lambda *e:(er.append(e),m.traceback.print_exception(*e))
    pausa(r,.5); return a
app(); CM=m.CATALOG_MAP; by=lambda g:[n for n in CM if n.startswith(g+' | ')]; E,O,S=by('Águia'),by('Orbital'),by('Suporte'); P0=m.CATALOG[0][0]; R=m.UI_REARM
def pick(i,n): a.rows[i][1].set(n); a.choose(i); r.update()
def limpa(i): a.rows[i][1].set(P0); a.choose(i); a.slots[i]['code']=''; a.rows[i][2].set(''); a.rows[i][3].set(''); a.save()
rearm=lambda:len([w for w in a.ui_grid.grid_slaves(row=11)])
def walk(w):
    yield w
    for c in w.winfo_children(): yield from walk(c)

print('INTERFACE')
ok(a.ui_page=='ops','abre em Operações')
ok([w.cget('text') for w in walk(a.ui_tabs['acoes'][0]) if isinstance(w,tk.Label) and w.cget('text')]==['Ações personalizadas'],'cinco abas com ícone e texto')
for W,H in((1000,650),(a.root.minsize()[0],560),(1280,720),(1600,900)):
    r.geometry(f'{W}x{H}+0+0'); pausa(r,.25)
    for k,_ in m.UI_PAGES:
        a.show_page(k); pausa(r,.12)
        ruim=[]
        for w in walk(r):
            if not w.winfo_viewable() or isinstance(w,(tk.Toplevel,tk.Tk)): continue
            if isinstance(w,(tk.Label,m.ttk.Checkbutton,m.OpsButton)) and w.master is not a.ui_grid and not isinstance(w,m.StrategyPicker):
                t=str(w.cget('text')) if not isinstance(w,m.OpsButton) else w.text
                if isinstance(w,m.OpsButton):
                    bb=w.bbox('all'); tx=[w.bbox(i) for i in w.find_all() if w.type(i)=='text']
                    if tx and (tx[0][0]<2 or tx[0][2]>w.winfo_width()-2): ruim.append(('botao',t))
                elif t and w.winfo_reqwidth()>w.winfo_width()+2 and w.cget('wraplength') in(0,'0') if isinstance(w,tk.Label) else w.winfo_reqwidth()>w.winfo_width()+2: ruim.append((t,w.winfo_reqwidth(),w.winfo_width()))
        assert not ruim,(W,H,k,ruim)
        assert a.toggle.winfo_viewable() and a.toggle.winfo_rooty()+a.toggle.winfo_height()<=H and a.ui_status['license'][1].winfo_viewable(),(W,k)
    print('  ok',W,'x',H,'sem cortes; botão e barra visíveis em todas as abas'); OK[0]+=1
r.geometry('1000x650+0+0'); a.show_page('ops'); pausa(r,.3)
pick(3,E[0]); ok(not a.ui_table.bar.winfo_ismapped(),'1000x650: 11 linhas sem rolagem')
ok(all(n==x for n,x in zip([a.rows[i][1].get() for i in range(3)],['Geral | Reforço','Geral | Farol S.O.S.','Geral | Reabastecimento'])),'nomes com categoria')
pk=[w for w in walk(a.ui_grid) if isinstance(w,m.StrategyPicker)]; longo=max(CM,key=len); a.rows[4][1].set(longo); r.update()
ok(longo in pk[4].display.get() and pk[4].winfo_reqwidth()<=pk[4].winfo_width(),f'nome mais longo cabe: {longo}'); limpa(4)
a.compact.set(True); a.ui_compact_changed(); pausa(r,.1); h=pk[0].winfo_height(); a.compact.set(False); a.ui_compact_changed(); pausa(r,.1); ok(h<pk[0].winfo_height(),'modo compacto reduz as linhas')

print('ESTRATÉGIAS E REARMAR ÁGUIA')
for i in range(3,10): limpa(i)
ok(rearm()==0 and len(a.slots)==10,'sem Águia, sem linha extra')
def cap(ns,nomes=None,**k):
    w=tk.Toplevel(r); a.review_icons(Image.new('RGB',(400,100)),[(i*.25,0,i*.25+.2,.9) for i in range(4)],{},None,[(n,.95,.2,n) if not k.get('duvida') or j!=1 else ('',.8,.01,n) for j,n in enumerate(ns)],w); r.update(); return w
cap([E[0],O[0],S[0],S[1]]); ok(rearm()==5 and [s['strategy'] for s in a.slots[3:7]]==[E[0],O[0],S[0],S[1]],'captura preenche e cria a linha')
cap([E[0],E[1],E[2],S[1]]); ok(rearm()==5 and len(a.slots)==11,'múltiplas Águias, uma linha só')
cap([O[0],O[1],S[0],S[1]]); ok(rearm()==0,'captura sem Águia remove')
pick(8,E[1]); ok(rearm()==5,'Águia manual cria'); pick(8,O[2]); ok(rearm()==0,'tirar a última remove')
w=cap([E[0],O[0],S[0],S[1]],duvida=1); ok(w.winfo_viewable() and a.slots[3]['strategy']==O[0],'baixa confiança pede confirmação e sugere'); 
ok([x for x in walk(w) if isinstance(x,m.StrategyPicker)][1].var.get()==O[0],'sugestão da mais parecida preservada'); w.destroy(); a.capture_busy=False
a.auto_confirm.set(False); a.ui_auto_confirm(); w=cap([E[0],O[0],S[0],S[1]]); ok(w.winfo_viewable(),'confirmação automática desligada: pede clique'); w.destroy(); a.auto_confirm.set(True); a.ui_auto_confirm()
a.rows[3][3].set('meteoro'); ok(a.cfg['voice_by_strategy'][O[0]]=='meteoro' and disk()['slots'][3]['phrase']=='meteoro','comando de voz editado e salvo')
a.rows[3][4].set('120'); ok(a.slots[3]['interval']==120 and disk()['slots'][3]['interval']==120,'intervalo individual')
ev=lambda ks,kc=0:types.SimpleNamespace(keysym=ks,keycode=kc,widget=None)
limpa(9)
for k in('Up','Left','Down'): a.capture_seq(ev(k),9)
ok(a.slots[9]['code']=='ULD' and a.rows[9][1].get()==P0,'estratégia personalizada por setas')
m.down=lambda k:k==18; a.capture_hot(ev('q',81),9); ok((a.slots[9]['mod'],a.slots[9]['key'])==(1,81) and a.rows[9][0].get()=='Alt+Q','atalho editado: Alt+Q')
m.down=lambda k:False
a.show_ms.set(False); a.ui_ms_changed(); r.update(); ok(len(a.ui_grid.grid_slaves(column=4))==0 and a.slots[3]['interval']==120,'coluna ms oculta, valor mantido')
pick(5,E[0]); ok(rearm()==4,'linha 11 respeita a coluna oculta'); a.show_ms.set(True); a.ui_ms_changed(); r.update(); ok(rearm()==5 and len(a.ui_grid.grid_slaves(column=4))==12,'coluna ms volta completa')
a.default_interval.set('70'); a.ui_default_interval(); ok(a.slots[0]['interval']==70 and a.slots[3]['interval']==120,'intervalo padrão: só mudam as linhas no padrão')

print('VOZ, ATALHOS E TROCA DE ABAS')
ok(list(a.devices)==['Padrão do Windows','Headset USB  [WASAPI]  #3','Webcam  [MME]  #1'],'lista de microfones'); a.device_var.set('Headset USB  [WASAPI]  #3'); a.select_device(); ok(disk()['mic_device']['name']=='Headset USB','microfone escolhido e salvo')
a.show_page('voz'); a.toggle_meter(); p=PROCS[-1]; p.say('voice_ready','Microfone aberto'); p.say('volume',42); pausa(r,.4); ok(a.volume_text.cget('text')=='42%' and a.ui_status['mic'][1].cget('text')=='Microfone em teste','teste de microfone e nível')
for k,_ in m.UI_PAGES: a.show_page(k); pausa(r,.05)
ok(a.meter_proc is p and not p.dead,'trocar de aba não fecha o microfone'); a.toggle_meter(); ok(p.dead,'parar teste')
a.actions[2].update(phrase='recarregar',output=82); n0,h0=len(PROCS),len(HK); a.switch(); pausa(r,.4)
ok(a.active and len(PROCS)==n0+1 and len(HK)==h0+1,'ativar: um registro de atalhos e um processo de voz'); p=PROCS[-1]
ok(a.toggle.cget('text')=='DESATIVAR ATALHOS E VOZ' and not a.toggle.primary,'botão no estado ativo'); p.say('voice_ready','Ouvindo'); pausa(r,.5)
ok(a.ui_status['hot'][1].cget('text')=='Atalhos ativos' and a.ui_status['voice'][1].cget('text')=='Voz ativa','barra de status ativa'); foto('/tmp/ativo.png')
ok(str(a.device_combo.cget('state'))=='disabled' and not a.ui_profile_save.enabled,'campos bloqueados enquanto ativo')
for _ in range(3):
    for k,_x in m.UI_PAGES: a.show_page(k); pausa(r,.03)
ok(a.active and a.voice_proc is p and not p.dead and not HK[-1][1].is_set() and len(PROCS)==n0+1 and len(HK)==h0+1,'15 trocas de aba: nada reiniciado')
a.show_page('config'); p.say('voice_result',['reforço',1.0]); pausa(r,.4); ok(SENT[-1][:2]==(0,'UDRLU') and SENT[-1][2]==70,'voz reconhecida em outra aba executa'); ok(a.ui_status['last'][1].cget('text')=='Último comando: reforço (100%)' and a.ui_score_var.get()=='100%','último comando na barra e no diagnóstico')
n=len(SENT); p.say('voice_result',['rearmar',.9]); pausa(r,.3); ok(SENT[-1][0]==10 and SENT[-1][1]=='UULUR','voz "rearmar" usa a linha 11')
n=len(SENT); p.say('voice_result',['reforço',.2]); pausa(r,.3); ok(len(SENT)==n,'abaixo da confiança é ignorado')
HK[-1][2].put(('hot',3)); pausa(r,.3); ok(SENT[-1][0]==3 and SENT[-1][2]==120,'atalho global executa com o intervalo da linha')
p.say('voice_result',['recarregar',.9]); pausa(r,.3); ok(SENT[-1][:2]==('acao',82),'ação personalizada por voz')
a.test.set(True); n=len(SENT); p.say('voice_result',['reforço',1.0]); pausa(r,.3); ok(len(SENT)==n and 'TESTE OK' in a.voice_status.cget('text'),'testar voz sem enviar teclas'); a.test.set(False)
a.overlay_enabled.set(False); a.overlay_changed(); a.overlay_seconds.set('3'); a.ui_overlay_seconds(); p.say('voice_result',['painel',.9]); pausa(r,.3); ok(a.overlay_enabled.get() and disk()['overlay_enabled'] is False,'painel por voz liga temporário'); pausa(r,3); ok(not a.overlay_enabled.get(),'e some no tempo configurado'); a.overlay_enabled.set(True); a.overlay_changed()
a.switch(); pausa(r,.3); ok(not a.active and p.dead and HK[-1][1].is_set() and a.toggle.cget('text')=='ATIVAR ATALHOS E VOZ','desativar encerra voz e atalhos'); ok(str(a.device_combo.cget('state'))=='readonly' and a.ui_profile_save.enabled,'campos liberados')
a.ptt.set(True); a.save(); a.capture_enabled.set(True); a.capture_ptt_only.set(True); a.switch(); pausa(r,.2); import base64
arg=json.loads(base64.b64decode(PROCS[-1].args[-1])); ok(arg['ptt_key']==121 and 'reconhecimento' in arg['phrases'],'PTT e captura por voz chegam ao mecanismo')
CAPS=[]; oc=a.capture_screen; a.capture_screen=lambda global_capture=False:CAPS.append(global_capture); PROCS[-1].say('voice_ready','x'); PROCS[-1].say('voice_result',['reconhecimento',.9]); pausa(r,.3); ok(CAPS==[True],'captura por voz'); HK[0][2].put(('hot',20)); pausa(r,.2); ok(CAPS==[True,True],'Ctrl+F11 global'); del a.capture_screen
a.switch(); a.ptt.set(False); a.capture_ptt_only.set(False); a.capture_enabled.set(False); a.save()
a.rows[0][3].set('munição'); a.switch(); pausa(r,.4); ok(not a.active and 'repetido' in MB[-1][2] and a.ui_status['hot'][1].cget('text')=='Falha ao ativar','comando repetido: erro claro e indicador vermelho'); a.rows[0][3].set('reforço'); a.switch(); pausa(r,.4); ok(a.active and a.ui_status['hot'][1].cget('text')=='Atalhos ativos','corrige e ativa'); a.switch()

print('OVERLAY')
cap([E[0],O[0],S[0],S[1]]); pausa(r,1.7)
class Win(tk.Toplevel):
    def attributes(s,*x): return None if x and x[0]=='-toolwindow' else super().attributes(*x)
Top=m.tk.Toplevel; o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:(0,0,1000,650); m.tk.Toplevel=Win; a.overlay=o
a.show_page('ops'); o.tick(); pausa(r,.5); m.tk.Toplevel=Top; ok(not o.failed and o.visible and len([w for w in walk(o.win) if isinstance(w,tk.Label) and w.cget('image')])==sum(bool(q['code']) for q in a.slots[3:])>=5,'mostra todas as linhas preenchidas + rearmar'); w1=o.win.winfo_reqwidth()
for k,_ in m.UI_PAGES: a.show_page(k); pausa(r,.4)
ok(o.visible and not o.failed,'segue ativo ao trocar de aba')
a.show_page('overlay'); a.ui_style['scale'].set(140); a.ui_style['alpha'].set(60); a.ui_style['arrows'].set(True); a.ui_style['theme'].set('Alto contraste'); a.ui_overlay_changed(); pausa(r,.8); ok(o.win.winfo_reqwidth()>w1 and abs(float(o.win.attributes('-alpha'))-.6)<.02 and disk()['overlay_style']['theme']=='Alto contraste','tamanho, opacidade, setas e tema aplicados e salvos'); foto('/tmp/ov.png')
for k in('icon','name','phrase','arrows'): a.ui_style[k].set(False)
a.ui_overlay_changed(); pausa(r,.6); ok(not o.failed and m.overlay_style(a.cfg)['name'],'tudo desmarcado: mantém o nome')
a.ui_overlay_drag(types.SimpleNamespace(x=a.ui_screen.winfo_width()-5,y=3)); pausa(r,.3); ok(a.overlay_x.get()==100 or a.overlay_x.get()>90,'arrastar posiciona')
ANS.append(True); a.ui_overlay_reset(); pausa(r,.6); ok(m.overlay_style(a.cfg)==m.UI_OVERLAY_DEFAULT and (a.overlay_x.get(),a.overlay_y.get())==(0,50),'restaurar padrão pede confirmação')
a.overlay_enabled.set(False); a.overlay_changed(); pausa(r,.2); ok(not o.visible and a.ui_status['overlay'][1].cget('text') in('Overlay OFF','Overlay ON'),'desligar esconde na hora'); pausa(r,.3); a.overlay_enabled.set(True); a.overlay_changed()

a.ui_style['alpha'].set(100); a.ui_overlay_changed(); pausa(r,.6); ok(float(o.win.attributes('-alpha'))<1 and o.visible,'opacidade 100% continua visível'); a.ui_style['alpha'].set(88); a.ui_overlay_changed(); pausa(r,.3)
sc=[w for w in walk(a.ui_frames['overlay']) if isinstance(w,m.UiScroll)][0]; r.geometry('1000x600+0+0'); pausa(r,.3); r.event_generate('<MouseWheel>',delta=-120,rootx=300,rooty=300,x=300,y=300); pausa(r,.1); ok(sc.canvas.yview()[0]>0,'roda do mouse rola a aba'); ok(not r.bind_class('TCombobox','<MouseWheel>'),'roda não troca seletores'); r.geometry('1000x650+0+0')
print('AÇÕES PERSONALIZADAS')
antes=copy.deepcopy(a.actions); a.show_page('acoes'); a.action_list(); ok(a.actions==antes,'abrir a aba não altera ações'); a.action_show(0); a.action_new(); i=a.ui_action_index; ok(i not in a.action_used(),'nova usa posição livre')
a.action_save(); ok('tecla' in a.ui_action_note.cget('text'),'exige a tecla'); a.action_output(ev('g',71)); a.action_save(); ok('comando de voz ou um atalho' in a.ui_action_note.cget('text'),'exige voz ou atalho')
m.down=lambda k:k==17; a.action_hot(ev('1',49)); ok('já utilizado' in a.ui_action_note.cget('text'),'atalho repetido é recusado'); a.action_hot(ev('F11',122)); ok('reservado' in a.ui_action_note.cget('text'),'Ctrl+F11 reservado'); m.down=lambda k:False; a.action_hot(ev('F6',117)); a.ui_action_vars['phrase'].set('granada'); a.ui_action_vars['interval'].set('80')
ok(a.action_save() and a.actions[i]==dict(phrase='granada',output=71,mod=0,key=117,interval=80) and disk()['actions'][i]['phrase']=='granada','criada e salva'); pausa(r,.2)
a.ui_action_vars['phrase'].set('bomba'); ANS.append(None); a.ui_action_list.selection_set('0'); pausa(r,.2); ok(a.ui_action_index==i and a.ui_action_list.selection()==(str(i),),'cancelar mantém a edição'); ANS.append(False); a.ui_action_list.selection_set('0'); pausa(r,.2); ok(a.ui_action_index==0 and a.actions[i]['phrase']=='granada','descartar volta ao salvo')
a.action_show(i); a.action_test(); pausa(r,3.5); ok(SENT[-1]==('acao',71,80) and 'Teste' in a.status.cget('text'),'testar envia depois de 3 s')
ANS.append(False); a.action_delete(); ok(a.actions[i]['output']==71,'excluir pede confirmação'); ANS.append(True); a.action_delete(); ok(a.actions[i]['output']==0 and a.actions[0]==antes[0] and a.actions[2]==antes[2],'exclui só a escolhida')

print('PERFIS')
a.show_page('ops'); ok(list(a.cfg['profiles'])==['Configuração padrão'],'configuração atual migrada para "Configuração padrão"'); a.profile_save(); ok(not a.profile_dirty(),'salvar perfil')
base=copy.deepcopy(a.slots[:10]); mic=a.cfg['mic_device']; a.ui_ask_name=lambda t,v='':NOME; NOME='Automatons — Solo'; a.profile_new(); ok(a.cfg['profile']==NOME,'criar')
for j in range(3,10): limpa(j)
pick(3,S[5]); a.rows[3][3].set('trovão'); a.rows[3][4].set('200'); a.conf.set('60'); a.save(); ok(a.profile_dirty() and rearm()==0,'alteração marca como não salvo')
ANS.append(None); a.profile_pick('Configuração padrão'); ok(a.cfg['profile']==NOME and a.slots[3]['strategy']==S[5],'cancelar a troca'); ANS.append(True); a.profile_pick('Configuração padrão'); r.update(); ok(a.slots[:10]==base and rearm()==5,'troca restaura tudo e recria o rearmar')
ok(a.conf.get()=='60' and a.cfg['mic_device']==mic,'opções globais não mudam com o perfil'); a.profile_pick('Automatons — Solo'); ok(a.rows[3][3].get()=='trovão' and a.slots[3]['interval']==200 and a.rows[3][4].get()=='200' and rearm()==0,'carregar o outro')
NOME='Cópia'; a.profile_duplicate(); ok(a.cfg['profile']=='Cópia' and len(a.cfg['profiles'])==3,'duplicar'); NOME='Farm de amostras'; a.profile_rename(); ok(list(a.cfg['profiles'])==['Configuração padrão','Automatons — Solo','Farm de amostras'],'renomear'); ANS.append(False); a.profile_delete(); ok(len(a.cfg['profiles'])==3,'excluir pede confirmação'); ANS.append(True); a.profile_delete(); ok(len(a.cfg['profiles'])==2 and a.cfg['profile']=='Configuração padrão','excluir'); pausa(r,.3)
a.switch(); pausa(r,.2); a.profile_pick('Automatons — Solo'); ok(a.cfg['profile']=='Configuração padrão','não troca com os atalhos ativos'); a.switch()

print('PERSISTÊNCIA E LICENÇA')
a.show_page('config'); pausa(r,.3); ok(a.ui_license['kind'].get()=='Vitalícia' and not a.ui_license_button.winfo_manager(),'vitalícia: sem botão de ativação')
a.license_session=licenca(m,'trial'); pausa(r,.4); ok(a.ui_license_button.winfo_viewable() and 'Vence em' in a.ui_license['until'].get(),'avaliação: validade e botão'); a.license_session=licenca(m)
r.geometry('1111x707+40+30'); pausa(r,.4); est=dict(s=copy.deepcopy(a.slots[:10]),ac=copy.deepcopy(a.actions),p=copy.deepcopy(a.cfg['profiles'])); a.close(); app()
ok(a.slots[:10]==est['s'] and a.actions==est['ac'] and a.cfg['profiles']==est['p'],'fecha e reabre com lista, ações e perfis'); ok(a.conf.get()=='60' and a.default_interval.get()=='70' and a.overlay_seconds.get()=='10','configurações preservadas'); ok(r.geometry()=='1111x707+40+30','tamanho da janela lembrado'); a.ui_reset_window(); pausa(r,.2); ok(r.winfo_width()==1100,'restaurar dimensões padrão')
a.cfg['ui_window']=[1100,720,9000,9000]; a.ui_window(); pausa(r,.2); ok(r.winfo_x()<r.winfo_screenwidth(),'monitor ausente: volta para a tela'); a.close()
print('erros de interface:',len(er)); assert not er; print('TOTAL',OK[0],'verificações ok'); sys.stdout.flush(); os._exit(0)
