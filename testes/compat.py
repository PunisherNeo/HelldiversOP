# 1) config gravada pela 1.2 abre na 1.3 sem perder nada; 2) a 1.2 abre a config gravada pela 1.3
from base_teste import *
import tempfile,shutil
sys.path.insert(0,'.')
d=tempfile.mkdtemp(); V12='/home/claude/backups/Helldivers 1.2'
import zipfile; exe12=tempfile.mkdtemp()+'/v12.exe'
z=zipfile.ZipFile(V12+'/Helldivers OP v1.2.zip'); open(exe12,'wb').write(z.read('Helldivers OP v1.2/Helldivers OP v1.2.exe'))
def abrir12():
    import base_teste as b
    src=open('base_teste.py').read().split("    antes=set")[0]
    os.environ.update(APPDATA=d+'/R',LOCALAPPDATA=d+'/L',USERPROFILE=d); sys.frozen=True; sys._MEIPASS=I_
    x=open(exe12,'rb').read(); ci=len(x)-88; _,pl,to,tl,_,_=struct.unpack('!8sIIII64s',x[ci:]); bb=len(x)-pl; t=x[bb+to:bb+to+tl]; q=0
    while q<tl:
        n,pos,cl,ul,fl,tc=struct.unpack('!IIIIBc',t[q:q+18])
        if t[q+18:q+n].rstrip(b'\0')==b'HelldiversOP': co=marshal.loads(zlib.decompress(x[bb+pos:bb+pos+cl]))
        q+=n
    m=types.ModuleType('hd12'); m.__file__=I_+'/HelldiversOP.pyw'; sys.modules['hd12']=m; exec(co,m.__dict__); return m
os.makedirs(d+'/L/SartiHD2Python',exist_ok=True)
m12=abrir12(); m12.hotkey_loop=lambda *a:None; r=m12.tk.Tk(); a=m12.App(r); r.update()
a.rows[3][1].set('Águia | Metralhamento da Águia'); a.choose(3); a.rows[3][3].set('rajada'); a.rows[4][4].set('90'); a.conf.set('65'); a.ptt.set(True); a.overlay_x.set(80); a.auto_confirm.set(False); a.cfg['auto_confirm']=False
a.actions[4].update(phrase='correr',output=81); a.save(); antes=json.loads(m12.CONFIG.read_text('utf-8')); r.destroy()
m=abrir('saida/t.exe',d); m.hotkey_loop=lambda *a:None; assert m.CONFIG==m12.CONFIG; r=m.tk.Tk(); a=m.App(r); r.update()
dep=json.loads(m.CONFIG.read_text('utf-8')); assert all(x.pop('output_mod')==0 for x in dep['actions']),'acoes antigas ficam sem combinacao'; dif={k for k in antes if antes[k]!=dep.get(k)}
print('1.2 -> 1.26: chaves perdidas ou mudadas:',dif or 'nenhuma','| novas:',sorted(set(dep)-set(antes)))
assert not dif and len(a.slots)==11 and a.conf.get()=='65' and a.ptt.get() and a.overlay_x.get()==80 and not a.auto_confirm.get() and a.actions[4]['phrase']=='correr'
a.rows[4][3].set('novo'); a.actions[4].update(output=121,output_mod=1); a.save(); r.destroy()
r=m12.tk.Tk(); a=m12.App(r); r.update(); print('1.26 -> 1.2:',a.slots[4]['phrase'],a.slots[4]['interval'],a.conf.get(),'| perfis guardados:',list(a.cfg['profiles'])); assert a.slots[4]['phrase']=='novo' and len(a.slots)==11 and a.actions[4]['output']==121 and 'output_mod' not in a.actions[4],'a 1.2 envia so a tecla'; print('combinada na 1.2: envia so a tecla'); sys.stdout.flush(); os._exit(0)
