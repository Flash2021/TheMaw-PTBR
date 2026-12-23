"""Gera os arquivos traduzidos em saida/ a partir de bruto/ (originais extraidos)."""
import sys,struct,zlib,os,re
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'traducao']
from arvore import *; from luastr import consts
import textos as T, fonte
class Edita:
    """acrescenta dados no fim da secao 0 de um GR2 e religa ponteiros"""
    def __init__(s,d): s.g=GR2(d); s.d=bytearray(d); s.novo=bytearray(); s.tam=s.g.sec[0][2]; s.muda={}
    def poe(s,b,al=4):
        while (s.tam+len(s.novo))%al: s.novo.append(0)
        o=s.tam+len(s.novo); s.novo+=b; return o
    def liga(s,p,o): assert p in s.g.ptr and s.g.ptr[p][0]==0; s.muda[p]=o
    def u32(s,p,v): struct.pack_into('<I',s.d,s.g.abs(p),v)
    def fecha(s):
        while len(s.novo)%4: s.novo.append(0)
        g=s.g; n=len(s.novo); d=s.d; corte=g.sec[0][1]+g.sec[0][2]; feitos=0
        for i,x in enumerate(g.sec):
            for k in range(x[8]):
                o=x[7]+12*k; f=struct.unpack_from('<I',d,o)[0]
                if (i,f) in s.muda: struct.pack_into('<I',d,o+8,s.muda[(i,f)]); feitos+=1
        assert feitos==len(s.muda)
        for i,x in enumerate(g.sec):
            b=32+g.secoff+44*i
            for c in (1,7,9):
                if x[c]>=corte and not(i==0 and c==1): struct.pack_into('<I',d,b+4*c,x[c]+n)
            if i==0: struct.pack_into('<II',d,b+8,x[2]+n,x[3]+n)
        d[corte:corte]=s.novo; struct.pack_into('<I',d,36,len(d)); struct.pack_into('<I',d,40,zlib.crc32(d[104:])); return bytes(d)
def textos(d,tab,caminho,rel):
    e=Edita(d); g=e.g; idd={}; it={}; lang=None
    for pp,t,p,v in walk(g,g.root_type,g.root_obj):
        if pp.endswith('/Language'): lang=v
        m=re.search(r'Strings\[(\d+)\]/(\w+)$',pp)
        if m and lang=='ENGLISH': it.setdefault(int(m[1]),{})[m[2]]=(p,v)
    usados=set()
    for i,r in it.items():
        k=r['StringID'][1]; c,q=r['StringValue'][1]; a=g.abs(q); en=g.d[a:a+2*c-2].decode('utf-16le')
        if k in tab:
            s=tab[k]; o=e.poe(s.encode('utf-16le')+b'\0\0'); p=r['StringValue'][0]
            e.u32(p,len(s)+1); e.liga(g.add(p,4),o); e.u32(r['StringLength'][0],len(s)); usados.add(k); rel.append((caminho,k,en,s))
        else: rel.append((caminho,k,en,None))
    assert set(tab)==usados,set(tab)-usados
    return e,it
def fontes(e,out):
    g=e.g; F={}; cur=None
    for pp,t,p,v in walk(g,g.root_type,g.root_obj):
        if pp.endswith('/Name') and '/ResourceData/Entries' in pp: cur=v
        if cur in('MawFonts0','MawFonts1','MawFonts2'):
            r=F.setdefault(cur,{})
            if pp.endswith('/TranslatorTable'): r['tt']=(p,v)
            m=re.search(r'Glyphs\[(\d+)\]/tu1$',pp)
            if m:
                if m[1]=='0': r['g0']=p
                r['n']=int(m[1])+1
    for nome,r in F.items():
        n=r['n']; q=r['g0']; c,tq=r['tt'][1]; ta=g.abs(tq); tt=lambda ch:struct.unpack_from('<h',g.d,ta+2*ord(ch))[0]
        G=[struct.unpack_from('<4H4h',g.d,g.abs(g.add(q,16*i))) for i in range(n)]
        gl={ch:G[tt(ch)][:7] for ch in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZñéêçÉ'}
        gl['_todos']=G; dds=open('bruto/textures/'+nome,'rb').read(); nd,met=fonte.monta(dds,gl)
        os.makedirs(out+'/textures',exist_ok=True); open(out+'/textures/'+nome,'wb').write(nd)
        # tabela de glifos aumentada
        pt=[k for k,v in g.ptr.items() if v==q]; assert len(pt)==1; ref=pt[0]; assert g.U(g.add(ref,-4))==n
        blob=g.d[g.abs(q):g.abs(q)+16*n]
        for i,(ch,m) in enumerate(met.items()):
            assert tt(ch)<=1 or True
            blob+=struct.pack('<4H4h',*m,0); struct.pack_into('<h',e.d,ta+2*ord(ch),n+i)
        e.liga(ref,e.poe(blob)); e.u32(g.add(ref,-4),n+len(met)); print(nome,n,'->',n+len(met))
def lua(d):
    for o,s in sorted(consts(d),reverse=True):
        if s in T.LUA: v=T.LUA[s].encode('ascii')+b'\0'; assert len(v)<=19; d=d[:o]+struct.pack('<I',len(v))+v+d[o+4+len(s)+1:]
    return d
def launcher(d):
    d=bytearray(d); pos=0x171d0; B=0x400000
    import pefile; pe=pefile.PE(data=bytes(d))
    for en,pt in T.LAUNCHER.items():
        k=b'\0\0'+en.encode('utf-16le')+b'\0\0'; i=-1; ach=[]
        while (i:=d.find(k,i+1,0x171ce))>=0:
            if i>=0xd000: ach.append(i+2)
        refs=[(a,m.start()) for a in ach for m in re.finditer(re.escape(struct.pack('<I',B+a)),bytes(d[:0xd000]))]
        assert len(refs)>=1,(en,ach); b=pt.encode('utf-16le')+b'\0\0'
        assert not any(d[pos:pos+len(b)]) and pos+len(b)<=0x18000
        d[pos:pos+len(b)]=b
        for a,r in refs: struct.pack_into('<I',d,r,B+pos)
        print('launcher',en,'->',pt,len(refs)); pos=(pos+len(b)+3)//4*4
    sec=struct.unpack_from('<I',d,60)[0]+24+224+40; assert d[sec:sec+6]==b'.rdata'; struct.pack_into('<I',d,sec+8,pos-0xd000)
    p2=pefile.PE(data=bytes(d)); p2.OPTIONAL_HEADER.CheckSum=p2.generate_checksum(); return bytes(p2.write())
if __name__=='__main__':
    out='saida/novo'; os.makedirs(out+'/loadonly/ui',exist_ok=True); rel=[]
    e,_=textos(open('bruto/loadonly/game.EgDaDatabase','rb').read(),T.JOGO,'game',rel); fontes(e,out); open(out+'/loadonly/game.EgDaDatabase','wb').write(e.fecha())
    e,_=textos(open('bruto/loadonly/global.EgDaDatabase','rb').read(),T.CREDITOS,'global',rel); open(out+'/loadonly/global.EgDaDatabase','wb').write(e.fecha())
    open(out+'/loadonly/ui/controlsmenuWin.lua','wb').write(lua(open('bruto/loadonly/ui/controlsmenuWin.lua','rb').read()))
    open(out+'/TheMaw.exe','wb').write(launcher(open(r'C:/Program Files (x86)/Steam/steamapps/common/The Maw/TheMaw.exe','rb').read()))
    print('== NAO TRADUZIDOS'); print([(a,k,en[:40]) for a,k,en,pt in rel if pt is None and k and 'BUFFER' not in en and not(a=='game' and k.isdigit())])
    print('== iguais',[k for a,k,en,pt in rel if en==pt])
