import struct,zlib,marshal,types,sys
def mods(p):
    d=open(p,'rb').read(); ci=d.rfind(b'MEI\014\013\012\013\016'); _,pl,to,tl,_,_=struct.unpack('!8sIIII64s',d[ci:ci+88]); b=ci+88-pl; t=d[b+to:b+to+tl]; q=0; r={}
    while q<tl:
        n,pos,cl,ul,fl,tc=struct.unpack('!IIIIBc',t[q:q+18]); raw=d[b+pos:b+pos+cl]; r[t[q+18:q+n].rstrip(b'\0').decode()]=zlib.decompress(raw) if fl else raw; q+=n
    return r
a=mods('/home/claude/hd_projeto/Helldivers OP 1.0/Helldivers OP.exe'); b=mods('saida/Helldivers OP v1.10/Helldivers OP.exe')
print('modulos alterados:',[k for k in a if a[k]!=b.get(k)],'| acrescentados:',set(b)-set(a))
def fl(c,p=''):
    r={}
    for k in c.co_consts:
        if isinstance(k,types.CodeType) and k.co_filename.endswith('.pyw'): r[(p+k.co_name,k.co_firstlineno)]=k; r.update(fl(k,p+k.co_name+'.'))
    return r
x,y=fl(marshal.loads(a['HelldiversOP'])),fl(marshal.loads(b['HelldiversOP']))
for k in x:
    if x[k]!=y[k]:
        f=lambda c:[z for z in c.co_consts if not isinstance(z,types.CodeType)]
        print(k,'bytecode igual:',x[k].co_code==y[k].co_code,[(u,v) for u,v in zip(f(x[k]),f(y[k])) if u!=v])
