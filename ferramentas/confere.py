"""Rele os arquivos gravados, compara com o que devia estar neles, mede larguras e desenha amostras."""
import sys,os,re,io,struct,zlib
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'traducao']
from arvore import *; import textos as T
from PIL import Image
def le(d):
    g=GR2(d); assert struct.unpack_from('<I',d,40)[0]==zlib.crc32(d[104:]) and g.total==len(d); S={};F={};lang=cur=None;tmp={}
    fora=[]
    for pp,t,p,v in walk(g,g.root_type,g.root_obj):
        if pp.endswith('/Language'): lang=v
        if pp.endswith('/Name') and '/ResourceData/Entries' in pp: cur=v
        m=re.search(r'Strings\[(\d+)\]/(\w+)$',pp)
        if m:
            tmp[m[2]]=v
            if m[2]=='StringValue':
                a=g.abs(v[1]); s=g.d[a:a+2*v[0]].decode('utf-16le'); assert s[-1]=='\0' and len(s)-1==tmp['StringLength'],s
                S[lang,tmp['StringID'],int(m[1])]=s[:-1]
        elif t!='str' or 1:
            if not('MawFonts' in str(cur) and ('Glyphs' in pp or 'Translator' in pp)): fora.append((pp,t,v if t!='arr16' else v[0]))
        if cur in('MawFonts0','MawFonts1','MawFonts2'):
            r=F.setdefault(cur,{'g':{}})
            if pp.endswith('TranslatorTable'): a=g.abs(v[1]); r['tt']=struct.unpack_from('<%dh'%v[0],g.d,a)
            m=re.search(r'Glyphs\[(\d+)\]/tu1$',pp)
            if m: r['g'][int(m[1])]=struct.unpack_from('<4H4h',g.d,g.abs(p))[:7]
            if pp.endswith('/YAdvance'): r['y']=v
            if pp.endswith('/Height'): r['h']=v
    return S,F,fora
def larg(F,f,s): r=F[f]; return max(sum(r['g'][r['tt'][ord(c)]][6] for c in l) for l in s.split('\n'))
def desenha(F,at,f,s,cor=(90,40,130,255)):
    r=F[f]; W=larg(F,f,s)+20; L=s.split('\n'); im=Image.new('RGBA',(W,int(r['h']*len(L))+6),cor)
    for j,l in enumerate(L):
        x=8
        for c in l:
            u1,v1,u2,v2,o,w,ad=r['g'][r['tt'][ord(c)]]; im.alpha_composite(at[f].crop((u1,v1,u2,v2)),(x+o,int(j*r['y'])+2)); x+=ad
    return im
if __name__=='__main__':
    novo='saida/novo/'; rd=lambda p:open(p,'rb').read()
    for n,tab in(('game',T.JOGO),('global',T.CREDITOS)):
        So,Fo,xo=le(rd(f'bruto/loadonly/{n}.EgDaDatabase')); Sn,Fn,xn=le(rd(f'{novo}loadonly/{n}.EgDaDatabase'))
        dif={k for k in So if So[k]!=Sn[k]}; assert set(So)==set(Sn)
        assert all(k[0]=='ENGLISH' and Sn[k]==tab[k[1]] for k in dif); assert all(Sn[k]==tab[k[1]] for k in Sn if k[0]=='ENGLISH' and k[1] in tab)
        nt=lambda x:[(a,b,c) for a,b,c in x if b not in('arr15','arr16')]
        assert nt(xo)==nt(xn); print(n,'textos trocados',len(dif),'resto identico',len(nt(xn)),'valores')
        if n=='game': F=Fn;FO=Fo;SG=Sn;SO=So
    at={f:Image.open(io.BytesIO(rd(novo+'textures/'+f))).convert('RGBA') for f in F}
    for f in F:
        a=rd('bruto/textures/'+f);b=rd(novo+'textures/'+f); assert len(a)==len(b); print(f,'blocos mudados',sum(a[i:i+16]!=b[i:i+16] for i in range(128,len(a),16)))
        falta={c for s in list(T.JOGO.values())+list(T.CREDITOS.values()) for c in s if c!='\n' and F[f]['tt'][ord(c)]<=1 }; print('  sem letra:',falta)
    E={k[1]:v for k,v in SG.items() if k[0]=='ENGLISH'}; O={k[1]:v for k,v in SO.items() if k[0]=='ENGLISH'}
    vis=set()
    for l in open('dados/layout.txt',encoding='utf-8'):
        k,w,r=[x.strip() for x in l.split(' | ')]
        if k not in T.JOGO: continue
        q=r.split(); f=q[0]; sx=float(q[1]); W=float(q[q.index('W')+1]); a=larg(F,f,E[k])*sx; b=larg(F,f,O[k])*sx
        if (k,f,sx,W) in vis: continue
        vis.add((k,f,sx,W))
        if a>W and True: print(f'QUEBRA {k} {w.split(">")[0]} pt={a:.0f} en={b:.0f} caixa={W:.0f}')
        elif a>b*1.45 and a-b>90: print(f'  largo {k} {w} pt={a:.0f} en={b:.0f}')
    am=[('MawFonts0','ãõôáàâéêíóúüç ñ ÁÂÃÀÉÊÍÓÔÕÚÇ ÈÜ AEIOUC'),('MawFonts0','Força Bruta - Classificação - Não - Órgão'),('MawFonts1','ãõôáàâéêíóúüç ñ ÁÂÃÀÉÊÍÓÔÕÚÇ ÈÜ AEIOUC'),('MawFonts1','Próxima fase, Configurações, Posição, Você é'),('MawFonts2','ãõôáàâéêíóúüç ñ ÁÂÃÀÉÊÍÓÔÕÚÇ ÈÜ AEIOUC'),('MawFonts2',T.JOGO['NotUnlockedDesc'][:70]+'\nConclusão, opções, vocês, Êxito, Ícone, Último')]
    ims=[desenha(F,at,*a) for a in am]; z=2; S=Image.new('RGBA',(max(i.width for i in ims),sum(i.height for i in ims)),(90,40,130,255)); y=0
    for i in ims: S.paste(i,(0,y)); y+=i.height
    S.save('docs/amostra.png'); print(S.size)
