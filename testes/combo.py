from base_teste import *
import tempfile
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t,flush=True); N+=1; assert c,t
P=set(); m.down=lambda k:k in P; SV=[]; RUIM=set()
def sv(k,up=False):
    if (k,up) in RUIM: raise OSError('Windows não aceitou')
    SV.append((k,up,time.monotonic()))
m.send_virtual=sv; m.ui_original_execute_action.__globals__['send_virtual']=sv
def envia(slot,cancel=None,gatilho=0,solta=None):
    SV.clear(); R=[]; c=cancel or threading.Event(); t=threading.Thread(target=m.execute_action,args=(slot,c,R.append,gatilho)); t.start()
    if solta: time.sleep(.2); meio=len(SV); P.clear(); t.join(5); return [x[:2] for x in SV],R,meio
    t.join(6); return [x[:2] for x in SV],R
print('ENVIO'); F10=121
ok(envia(dict(output=F10,output_mod=1,interval=50))==([(18,False),(F10,False),(F10,True),(18,True)],['Ação enviada: Alt+F10 (50 ms)']),'Alt+F10: Alt desce, F10 desce, F10 sobe, Alt sobe')
ok(SV[1][2]-SV[0][2]>=.025 and .045<=SV[2][2]-SV[1][2]<.2,'tempo entre as teclas e intervalo respeitados')
ok(envia(dict(output=F10,output_mod=2,interval=20))[0]==[(17,False),(F10,False),(F10,True),(17,True)],'Ctrl+F10')
x=envia(dict(output=77,output_mod=7,interval=20)); ok(x[0]==[(17,False),(18,False),(16,False),(77,False),(77,True),(16,True),(18,True),(17,True)] and 'Ctrl+Alt+Shift+M' in x[1][0],'Ctrl+Alt+Shift+M: solta na ordem inversa')
ok(envia(dict(output=86,output_mod=0,interval=20))[0]==[(86,False),(86,True)] and envia(dict(output=86,interval=20))[0]==[(86,False),(86,True)],'tecla sozinha continua igual')
RUIM.add((F10,False)); x=envia(dict(output=F10,output_mod=3,interval=20)); RUIM.clear(); ok(x[0][:2]==[(17,False),(18,False)] and {(17,True),(18,True)}<=set(x[0]) and 'não aceitou' in x[1][0],'erro no meio: Ctrl e Alt são soltos'); 
c=threading.Event(); threading.Timer(.15,c.set).start(); x=envia(dict(output=F10,output_mod=1,interval=500),c); ok(not x[0] and x[1]==['Ação cancelada.'],'pausar antes do envio: nada é enviado')
c=threading.Event(); threading.Timer(.75,c.set).start(); x=envia(dict(output=F10,output_mod=1,interval=500),c); ok(x[0]==[(18,False),(F10,False),(F10,True),(18,True)],'pausar com a tecla apertada: solta tudo')
P.add(17); x=envia(dict(output=F10,output_mod=1,interval=20),solta=1); ok(x[2]==0 and len(x[0])==4,'atalho com Ctrl: espera você soltar o Ctrl antes de enviar'); P.clear()
print('CONFIGURAÇÃO'); A=m.action_slots
ok(A([dict(phrase='x',output=F10,output_mod=1)])[0]['output_mod']==1 and all(i['output_mod']==0 for i in A(None)),'campo novo lido; ausente vale 0'); ok([A([dict(phrase='x',output=k,output_mod=v)])[0]['output_mod'] for k,v in((F10,'abc'),(F10,None),(F10,99),(17,3),(0,2))]==[0,0,3,1,0],'valores estranhos não quebram')
velho=dict(phrase='Curar',output=86,mod=2,key=117,interval=80); ok(A([velho])[0]==dict(velho,output_mod=0),'ações de antes continuam iguais')
print('TELA'); r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); r.geometry('1000x650+0+0'); a.show_page('acoes'); pausa(r,.5); ev=lambda s,k:types.SimpleNamespace(keysym=s,keycode=k)
V=a.ui_action_vars; NOTA=lambda:a.ui_action_note.cget('text'); M=lambda:[a.ui_action_mods[b].get() for b in(2,1,4)]; disco=lambda:json.loads(m.CONFIG.read_text('utf-8'))
a.action_new(); i=a.ui_action_index; V['phrase'].set('salvar clipe'); P.add(18); a.action_output(ev('Alt_L',18)); ok(V['output'].get() and M()==[0,0,0],'só o Alt apertado ainda não é combinação'); a.action_output(ev('F10',F10)); P.clear()
ok(V['output'].get()=='Alt+F10' and M()==[0,1,0],'apertar Alt+F10 no campo'); ok(a.action_save() and a.actions[i]['output_mod']==1 and disco()['actions'][i]['output_mod']==1,'salva na configuração'); ok(a.ui_action_list.item(str(i),'values')[0]=='Alt+F10','lista mostra Alt+F10')
a.ui_action_mods[1].set(False); a.ui_action_mods[2].set(True); a.action_output_mods(); ok(V['output'].get()=='Ctrl+F10' and a.action_changed() and 'menu de estratégias' in NOTA(),'marcar Ctrl e desmarcar Alt com o mouse: Ctrl+F10, com o aviso do menu'); a.action_save(); pausa(r,.2); foto('/tmp/c_1000.png')
a.action_output(ev('g',71)); ok(V['output'].get()=='G' and M()==[0,0,0] and not NOTA(),'tecla sozinha volta a ficar sem combinação'); a.action_output(None); a.ui_action_mods[2].set(True); a.action_output_mods(); ok(V['output'].get()=='' and M()==[0,0,0],'sem tecla, marcar Ctrl não inventa combinação')
P.add(18); a.action_output(ev('F4',115)); P.clear(); ok('fecha a janela' in NOTA(),'Alt+F4 avisa')
def tenta(mods,k,hot=(0,0)):
    a.ui_action_draft.update(output=k,output_mod=mods,mod=hot[0],key=hot[1]); s=a.action_save(); return s,NOTA()
L=next(s for s in a.slots if s['code'] and s['key']); ok(tenta(L['mod'],L['key'])[0] is False and 'linha' in NOTA(),'recusa o atalho de uma estratégia: '+NOTA()); ok(tenta(L['mod']|4,L['key'])[0] is False,'e a versão com Shift dele'); ok(tenta(2,122)[0] is False and 'captura' in NOTA(),'recusa Ctrl+F11'); ok(tenta(2,120)[0] is False and 'silenciar' in NOTA(),'recusa Ctrl+F9')
ok(tenta(1,F10,(1,F10))[0] is False and 'igual ao atalho' in NOTA(),'recusa enviar o próprio atalho'); ok(tenta(1,F10,(2,117))[0],'Alt+F10 no atalho Ctrl+F6: aceita')
a.action_new(); j=a.ui_action_index; V['phrase'].set('teste'); ok(tenta(2,117)[0] is False and 'outra ação' in NOTA(),'recusa o atalho de outra ação'); ok(tenta(0,71,(1,F10))[0] is False and 'outra ação envia' in NOTA(),'recusa atalho igual ao que outra ação envia'); a.action_show(i)
print('USO'); SV.clear(); a.active=True; a.macros={m.ACTION_BASE+i:dict(a.actions[i],index=m.ACTION_BASE+i,kind='action')}; a.run_macro(m.ACTION_BASE+i,False); pausa(r,1); a.active=False; ok([x[:2] for x in SV]==[(18,False),(F10,False),(F10,True),(18,True)],'comando de voz envia Alt+F10')
SV.clear(); a.action_test(); ok('Alt+F10 será enviada' in a.status.cget('text'),'Testar mostra a combinação'); pausa(r,3.6); ok(len(SV)==4 and 'Alt+F10' in a.status.cget('text'),'Testar envia a combinação')
r.geometry('%dx560+0+0'%r.winfo_reqwidth()); pausa(r,.5); foto('/tmp/c_min.png'); ok(a.ui_action_list.winfo_height()>=80 and all(w.winfo_rootx()+w.winfo_width()<=r.winfo_rootx()+r.winfo_width() for w in a.ui_action_buttons.values()),'janela mínima: tudo cabe')
est=json.loads(json.dumps(a.actions)); a.close(); r=tk.Tk(); r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); a.license_session=licenca(m); ok(a.actions==est and a.actions[i]['output_mod']==1,'fecha e reabre: a combinação continua')
a.show_page('acoes'); a.action_show(i); m.messagebox.askyesno=lambda *x,**k:True; a.action_delete(); ok(a.actions[i]['output_mod']==0 and a.actions[i]['output']==0,'excluir limpa a combinação'); ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
