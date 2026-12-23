"""Descompacta as secoes GR2 com compressao 2 (Oodle1), usadas nos .EgDaDatabase dos DLCs. Uso: oodle1.py arquivo..."""
import sys,struct,re
from bisect import bisect_right
class Dec:
    def __init__(s,b): s.b=b+bytes(16); s.p=0; s.n=b[0]>>1; s.d=0x80
    def decode(s,m):
        while s.d<=0x800000:
            s.n=(s.n<<8)|((s.b[s.p]<<7)&0x80)|(s.b[s.p+1]>>1); s.p+=1; s.d<<=8
        s.q=s.d//m; return min(s.n//s.q,m-1)
    def commit(s,m,v,e):
        s.n-=s.q*v
        s.d=s.q*e if v+e<m else s.d-s.q*v
    def dc(s,m):
        v=s.decode(m); s.commit(m,v,1); return v
class Win:
    def __init__(s,mx,cap):
        s.tot=4; s.cap=cap+1; s.r=[0,0x4000]; s.w=[4]; s.v=[0]; s.inc=4; s.tr=8
        s.tw=max(256,min(32*mx,15160)); s.ic=min(2*mx,s.tw//2-32) if mx>64 else 128
    def ranges(s):
        k=8*0x4000//s.tot; a=0; s.r=[]
        for w in s.w: s.r.append(a); a+=w*k//8
        s.r.append(0x4000)
        if s.inc>s.ic//2: s.tr=s.tot+s.ic
        else: s.inc*=2; s.tr=s.tot+s.inc
    def weights(s):
        w,v=s.w,s.v
        for i in range(len(w)): w[i]//=2
        s.tot=sum(w); i=1
        while i<len(w):
            while i<len(w) and w[i]==0:
                w[i],w[-1]=w[-1],w[i]; v[i],v[-1]=v[-1],v[i]; w.pop(); v.pop()
            i+=1
        if len(w)>1:
            i=max(range(1,len(w)),key=lambda k:(w[k],-k)); w[i],w[-1]=w[-1],w[i]; v[i],v[-1]=v[-1],v[i]
        if len(w)<s.cap and w[0]==0: w[0]=1; s.tot+=1
    def get(s,d,m):
        if s.tot>=s.tr:
            if s.tr>=s.tw: s.weights()
            s.ranges()
        x=d.decode(0x4000); i=bisect_right(s.r,x)-1; d.commit(0x4000,s.r[i],s.r[i+1]-s.r[i])
        s.w[i]+=1; s.tot+=1
        if i>0: return s.v[i]
        if len(s.w)>=len(s.r) and d.dc(2)==1:
            i=len(s.r)+d.dc(len(s.w)-len(s.r)+1)-1; s.w[i]+=2; s.tot+=2; return s.v[i]
        s.w.append(2); s.tot+=2; s.v.append(0)
        if len(s.w)==s.cap: s.tot-=s.w[0]; s.w[0]=0
        s.v[-1]=d.dc(m); return s.v[-1]
def solta(b,tam,s0,s1):
    if not b: return bytes(tam)
    d=Dec(b[36:]); o=bytearray()
    for k,fim in enumerate((s0,s1,tam)):
        a,c=struct.unpack_from('<II',b,k*12); z=b[k*12+8:k*12+12]
        dm,bm,dn,hn=a&511,a>>9,c&511,c>>19
        lo=min(bm+1,4); mi=min(bm//4+1,256); hi=bm//1024+1
        L=Win(lo-1,lo); H=Win(hi-1,hn+1); M=[Win(mi-1,mi) for _ in range(hi)]
        D=[Win(dm-1,dn) for _ in range(4)]; S=[Win(64,z[3-i]) for i in range(4) for _ in range(16)]+[Win(64,z[0])]
        n=0; br=0
        while len(o)<fim:
            br=S[br].get(d,65)
            if br:
                t=br+1 if br<61 else (128,192,256,512)[br-61]; r=min(bm,n)
                x=L.get(d,lo); y=H.get(d,r//1024+1); w=M[y].get(d,min(r//4+1,256)); q=(y<<10)+(w<<2)+x+1
                assert q<=len(o),(k,len(o),q)
                for _ in range(t): o.append(o[-q])
                n+=t
            else: o.append(D[n%4].get(d,dm)); n+=1
        assert len(o)==fim,(k,len(o),fim)
    return bytes(o)
def secoes(d):
    # tabela de secoes: cabecalho de 32 + info; 44 bytes por secao
    off=32+struct.unpack_from('<I',d,32+12)[0]; n=struct.unpack_from('<I',d,32+16)[0]
    for i in range(n):
        c,p,z,t,al,s0,s1=struct.unpack_from('<7I',d,off+44*i)
        yield i,c,(d[p:p+z] if c==0 else solta(d[p:p+z],t,s0,s1) if t and z else b'')
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read(); print('==',f,len(d))
        for i,c,o in secoes(d):
            if not o: continue
            u=sorted({m.group().decode('utf-16le') for m in re.finditer(rb'(?:[\x20-\x7e\xa0-\xff]\x00){3,}',o)})
            a=sorted({m.group().decode() for m in re.finditer(rb'[\x20-\x7e]{4,}',o)})
            print(' secao',i,'comp',c,len(o),'| UTF-16:',len(u),u[:80],'| ASCII:',len(a),a[:60] if len(d)<9000 else [x for x in a if ' ' in x and len(x)>7][:60])
