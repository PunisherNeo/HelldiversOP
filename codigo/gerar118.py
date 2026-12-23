import marshal,types,struct,zlib,sys
src,out,alt=sys.argv[1:4]
d=open(src,'rb').read(); M=b'MEI\014\013\012\013\016'
ci=d.rfind(M); magic,plen,toff,tlen,pyv,lib=struct.unpack('!8sIIII64s',d[ci:ci+88]); assert ci+88==len(d)
base=len(d)-plen; toc=d[base+toff:base+toff+tlen]
ents=[];p=0
while p<tlen:
    n,pos,cl,ul,fl,tc=struct.unpack('!IIIIBc',toc[p:p+18]); ents.append([pos,cl,ul,fl,tc,toc[p+18:p+n]]); p+=n
camada=compile(open(alt,encoding='utf-8').read(),'HelldiversOP_v118.py','exec',dont_inherit=True)
def injetar(co):
    # if __name__ == '__main__':  exec(camada, globals());  sys.exit(main())
    import bytecode as B
    b=B.Bytecode.from_code(co)
    at=[i for i,x in enumerate(b) if isinstance(x,B.Instr) and x.lineno==2702][0]
    I=lambda n,*a:B.Instr(n,*a,lineno=2702)
    b[at:at]=[I('PUSH_NULL'),I('LOAD_NAME','exec'),I('LOAD_CONST',camada),I('PUSH_NULL'),I('LOAD_NAME','globals'),I('CALL',0),I('CALL',2),I('POP_TOP')]
    return b.to_code()
N=[0]
def versao(co,fn=''):
    # so textos exibidos: titulo da janela, log e descricao do modulo
    alvo={'<module>','App','__init__','refresh_license_display','capture_screen','voice_worker','header_draw'}
    cs=[]
    for k in co.co_consts:
        if isinstance(k,types.CodeType) and k.co_name in alvo: k=versao(k)
        elif isinstance(k,str) and len(k)<400 and ('Helldivers OP' in k or 'Captura 1.0' in k or 'V1.0' in k) and '1.0' in k: k=k.replace('1.0','1.18'); N[0]+=1
        cs.append(k)
    return co.replace(co_consts=tuple(cs))
body=b'';newents=[]
for e in ents:
    pos,cl,ul,fl,tc,nm=e; raw=d[base+pos:base+pos+cl]
    if nm.rstrip(b'\0')==b'HelldiversOP':
        co=marshal.loads(zlib.decompress(raw) if fl else raw)
        co=injetar(versao(co))
        u=marshal.dumps(co); ul=len(u); raw=zlib.compress(u,9) if fl else u
    # preserva o alinhamento original do arquivo
    if tc in(b'z',b'Z'): body+=b'\0'*(-len(body)%16) if pos%16==0 else b''
    newents.append((len(body),len(raw),ul,fl,tc,nm)); body+=raw
t=b''.join(struct.pack('!IIIIBc',18+len(e[5]),*e[:5])+e[5] for e in newents)
pkg=body+t; pkg+=struct.pack('!8sIIII64s',M,len(pkg)+88,len(body),len(t),pyv,lib)
r=bytearray(d[:base]+pkg)
pe=struct.unpack('<I',r[60:64])[0]; o=pe+24+64; r[o:o+4]=b'\0'*4
b=bytes(r)+b'\0'*(-len(r)%2); s=sum(struct.unpack('<%dH'%(len(b)//2),b))
while s>>16: s=(s&0xffff)+(s>>16)
r[o:o+4]=struct.pack('<I',s+len(r)); open(out,'wb').write(r); print('gerado',len(r),'textos de versao',N[0])
