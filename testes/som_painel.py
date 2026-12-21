from base_teste import *
import tempfile
from PIL import Image
EXE=sys.argv[1] if len(sys.argv)>1 else 'saida/t.exe'; cfg=tempfile.mkdtemp(); m=abrir(EXE,cfg); tk=m.tk; m.hotkey_loop=lambda *a:None; N=0
def ok(c,t):
    global N; print('  ok' if c else '  FALHOU',t); N+=1; assert c,t
MSG=[]
for f in('showwarning','showinfo','showerror'): setattr(m.messagebox,f,lambda *a,**k:MSG.append(a[1]))
I=tempfile.mkdtemp(); os.makedirs(I+'/sons'); open(I+'/sons/identificado.mp3','wb').write(open('/home/claude/som/identificado.mp3','rb').read()); sys._MEIPASS=I
MCI=[]
class WM:
    def mciSendStringW(s,cmd,*a): MCI.append(cmd); return 0
real=m.C.WinDLL; m.C.WinDLL=lambda n,*x,**k: WM() if n=='winmm' else real(n,*x,**k)
r=tk.Tk(); er=[]; r.report_callback_exception=lambda *e:er.append(e); a=m.App(r); r.geometry('1000x650+0+0'); pausa(r,.5)
print('SOM')
seg=['Orbital | Ataque orbital de precisão','Águia | Metralhamento da Águia','Suporte | RS-422 Railgun','Sentinela | A/AC-8 Canhão automático sentinela']
def captura(seguras):
    MCI.clear(); a.capture_busy=False; w=tk.Toplevel(r)
    a.review_icons(Image.new('RGB',(640,360)),[(0,0,.1,.1)]*4,{},None,[(n,.95,.2,n) if seguras else ('',.5,.01,n) for n in seg],w); pausa(r,.3); return w
ok(a.capture_sound.get() and a.capture_volume.get()==80,'vem ligado, volume 80%')
captura(True); ok(any(c.startswith('open "'+I) for c in MCI) and 'play hdop_identificado from 0' in MCI and 'setaudio hdop_identificado volume to 800' in MCI,'confirmação automática toca o som')
w=captura(False); ok(not MCI,'quando abre a conferência, não toca'); w.destroy()
a.auto_confirm.set(False); a.ui_auto_confirm(); w=captura(True); ok(not MCI,'com a confirmação automática desligada, não toca'); w.destroy(); a.auto_confirm.set(True); a.ui_auto_confirm()
a.capture_sound.set(False); a.ui_sound_changed(); captura(True); ok(not MCI,'silenciado: não toca')
D=lambda:json.loads(m.CONFIG.read_text('utf-8')); ok(D()['capture_sound'] is False,'silenciar fica salvo')
MCI.clear(); a.ui_play_sound(test=True); ok('play hdop_identificado from 0' in MCI,'botão Testar toca mesmo silenciado')
a.capture_volume.set(30); a.ui_sound_changed(); MCI.clear(); a.ui_play_sound(test=True); ok('setaudio hdop_identificado volume to 300' in MCI and D()['capture_volume']==30,'volume aplicado e salvo')
a.capture_sound.set(True); a.ui_sound_changed()
os.rename(I+'/sons/identificado.mp3',I+'/x'); MCI.clear(); captura(True); ok(not MCI and not er,'sem o arquivo: aplica a captura sem erro'); MSG.clear(); a.ui_play_sound(test=True); ok(MSG and 'não foi encontrado' in MSG[0],'Testar avisa que falta o arquivo'); os.rename(I+'/x',I+'/sons/identificado.mp3')
class Ruim:
    def mciSendStringW(s,cmd,*a): return 263 if cmd.startswith('open') else 0
m.C.WinDLL=lambda n,*x,**k: Ruim() if n=='winmm' else real(n,*x,**k); captura(True); ok(not er,'Windows recusa o MP3: nada quebra'); m.C.WinDLL=lambda n,*x,**k: WM() if n=='winmm' else real(n,*x,**k)
print('PAINEL LADO A LADO')
for i,n in enumerate(['Suporte | RS-422 Railgun','Orbital | Ataque orbital de precisão','Águia | Metralhamento da Águia','Sentinela | A/AC-8 Canhão automático sentinela','Suporte | RS-422 Railgun']): a.rows[3+i][1].set(n); a.choose(3+i)
r.update(); a.show_page('overlay'); pausa(r,.5)
ok(a.ui_style['layout'].get()=='Vertical','padrão continua vertical (um embaixo do outro)')
a.ui_style['layout'].set('Horizontal'); a.ui_overlay_layout(); pausa(r,.6)
ok(a.overlay_x.get()==50 and a.overlay_y.get()==0 and D()['overlay_style']['layout']=='Horizontal','Horizontal: vai para o topo, no meio, e fica salvo')
p=a.ui_sample.winfo_children()[0]; linhas=[c for c in p.winfo_children() if isinstance(c,tk.Frame)]
print('   ',[(c.winfo_x(),c.winfo_y()) for c in linhas]); ok(len(set(c.winfo_y() for c in linhas))==1 and [c.winfo_x() for c in linhas]==sorted(c.winfo_x() for c in linhas) and p.winfo_reqwidth()>p.winfo_reqheight()*3,f'estratégias lado a lado ({len(linhas)}, {p.winfo_reqwidth()}x{p.winfo_reqheight()} px)')
foto('/tmp/h_tela.png')
print('   ',repr(a.ui_sample_note.cget('text')),p.winfo_reqwidth(),a.ui_sample.master.winfo_width()); ok('reduzida' in a.ui_sample_note.cget('text') and p.winfo_reqwidth()<=a.ui_sample.master.winfo_width(),'amostra cabe no quadro e avisa que está reduzida')
x,y,pw,ph=m.overlay_position((0,0,1920,1080),1100,77,50,0); ok(y==0 and abs((x+pw/2)-960)<2,'no jogo: colado na borda de cima, centralizado')
B=[0,0,1920,1080]; o=m.LoadoutOverlay(a); o.passive_style=lambda:1; o.game_bounds=lambda:tuple(B)
class Win(tk.Toplevel):
    def attributes(s,*x): return None if x and x[0]=='-toolwindow' else super().attributes(*x)
T=m.tk.Toplevel; m.tk.Toplevel=Win
a.ui_style['base'].set(True); a.ui_style['scale'].set(160); a.ui_style['arrows'].set(True); a.ui_overlay_changed(); pausa(r,.3)
for W_,H_ in((1920,1080),(1366,768)):
    B[2:]=W_,H_; o.render(m.overlay_items(a.cfg,a.slots)); ok(o.win.winfo_reqwidth()<=W_,f'9 estratégias a 160% com setas cabem na largura de {W_}: {o.win.winfo_reqwidth()} px')
m.tk.Toplevel=T
a.ui_style['scale'].set(100); a.ui_style['arrows'].set(False); a.ui_style['base'].set(False); a.ui_overlay_changed(); pausa(r,.3)
B[2:]=1920,1080; o.render(m.overlay_items(a.cfg,a.slots)); o.win.geometry('+0+0'); o.win.deiconify(); pausa(r,.4); foto('/tmp/h_jogo.png'); print('    tamanho no jogo',o.win.winfo_reqwidth(),o.win.winfo_reqheight()); o.win.withdraw()
a.ui_style['layout'].set('Vertical'); a.ui_overlay_layout(); pausa(r,.5); ok(a.overlay_x.get()==0 and a.overlay_y.get()==50,'voltar para Vertical: volta para a esquerda')
p=a.ui_sample.winfo_children()[0]; linhas=[c for c in p.winfo_children() if isinstance(c,tk.Frame)]; ok(len(set(c.winfo_x() for c in linhas))==1,'e um embaixo do outro de novo')
a.ui_style['layout'].set('Horizontal'); a.ui_overlay_layout(); m.messagebox.askyesno=lambda *x,**k:True; a.ui_overlay_reset(); pausa(r,.4); ok(a.ui_style['layout'].get()=='Vertical','Restaurar padrão volta para Vertical')
a.show_page('voz'); pausa(r,.4); foto('/tmp/s_voz.png')
ok(not er,'sem erros '+str(er[:1])); print('TOTAL',N); sys.stdout.flush(); os._exit(0)
