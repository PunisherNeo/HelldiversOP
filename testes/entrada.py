# executa o modulo como o exe faz (__name__ == '__main__') num modo de linha de comando
from base_teste import *
import tempfile
src=open('base_teste.py').read()
cfg=tempfile.mkdtemp(); os.environ.update(APPDATA=cfg,LOCALAPPDATA=cfg,USERPROFILE=cfg); sys.frozen=True; sys._MEIPASS=I_
d=open('saida/t.exe','rb').read(); ci=len(d)-88; _,pl,to,tl,_,_=struct.unpack('!8sIIII64s',d[ci:]); b=len(d)-pl; t=d[b+to:b+to+tl]; q=0
while q<tl:
    n,pos,cl,ul,fl,tc=struct.unpack('!IIIIBc',t[q:q+18])
    if t[q+18:q+n].rstrip(b'\0')==b'HelldiversOP': co=marshal.loads(zlib.decompress(d[b+pos:b+pos+cl]))
    q+=n
sd=sys.modules['sounddevice']; sd.query_devices.return_value=[dict(name='Mic',hostapi=0,max_input_channels=1,default_samplerate=48000)]; sd.query_hostapis.return_value=[dict(name='WASAPI')]
sys.argv=['x','--list-devices']; g=dict(__name__='__main__',__file__=I_+'/HelldiversOP.pyw',__builtins__=__builtins__)
try: exec(co,g)
except SystemExit as e: print('saida',e.code,'| camada instalada:',g['App'].__init__.__name__)
