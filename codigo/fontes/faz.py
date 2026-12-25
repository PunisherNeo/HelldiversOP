from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
f=TTFont('Oxanium.ttf'); f=instancer.instantiateVariableFont(f,{'wght':700})
o=subset.Options(); o.layout_features=['*']; o.name_IDs=['*']; o.notdef_outline=True; s=subset.Subsetter(o); s.populate(unicodes=list(range(32,127))+[0xa0]+[ord(c) for c in 'ÁÀÂÃÉÊÍÓÔÕÚÇáàâãéêíóôõúç·×']); s.subset(f)
upm=f['head'].unitsPerEm; H=f['OS/2'].sCapHeight or 700; print('upm',upm,'altura',H)
def poli(nome,uni,adv,P):
    p=TTGlyphPen(None)
    for c in P:
        p.moveTo(c[0]); [p.lineTo(q) for q in c[1:]]; p.closePath()
    g=p.glyph(); f['glyf'][nome]=g; g.recalcBounds(f['glyf']); f['hmtx'][nome]=(adv,g.xMin)
    if nome not in f.getGlyphOrder(): f.setGlyphOrder(f.getGlyphOrder()+[nome])
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap[uni]=nome
u=upm/1000
E=lambda L:[[(round(x*u),round(y*u)) for x,y in c] for c in L]
poli('seta',0x2193,round(560*u),E([[(225,700),(335,700),(335,235),(445,345),(520,270),(280,20),(40,270),(115,345),(225,235)]]))
poli('visto',0x2713,round(640*u),E([[(40,330),(118,408),(240,286),(522,568),(600,490),(240,130)]]))
nome='HDOP Contador'
for r in list(f['name'].names):
    if r.nameID in(1,16,21): r.string=nome
    elif r.nameID in(2,17,22): r.string='Regular'
    elif r.nameID==4: r.string=nome
    elif r.nameID==6: r.string='HDOPContador-Regular'
    elif r.nameID==3: r.string='HDOP Contador; derivada de Oxanium Bold'
    elif r.nameID==25: f['name'].names.remove(r)
f['OS/2'].usWeightClass=400; f['OS/2'].fsSelection=(f['OS/2'].fsSelection&~0x21)|0x40; f['head'].macStyle=0
f['maxp'].numGlyphs=len(f.getGlyphOrder()); f.save('contador.ttf')
t=TTFont('contador.ttf'); print(t['name'].getDebugName(1),t['name'].getDebugName(2),t['name'].getDebugName(13)[:50],len(t.getGlyphOrder()))
