"""Percorre um GR2 pelos tipos e devolve (caminho, tipo, posicao, valor)."""
import struct
from gr2 import GR2
SZ={8:4,10:4,11:1,12:1,13:1,14:1,15:2,16:2,17:2,18:2,19:4,20:4,21:2,22:4}
FM={10:'f',11:'b',12:'B',13:'b',14:'B',15:'h',16:'H',17:'h',18:'H',19:'i',20:'I',21:'H',22:'I'}
def members(g,p,c={}):
    k=(id(g),p)
    if k in c: return c[k]
    r=[]; q=p
    while g.U(q):
        nm=g.ptr.get(g.add(q,4)); r.append((g.U(q),g.cstr(nm) if nm else '',g.ptr.get(g.add(q,8)),max(1,g.U(g.add(q,12))))); q=g.add(q,32)
    c[k]=r; return r
def msize(g,m):
    t,n,rf,w=m
    if t==1: return tsize(g,rf)*w
    return {2:4,3:8,4:8,5:8,6:4,7:12,8:4,9:68}.get(t,SZ.get(t,0))*w
def tsize(g,p): return sum(msize(g,m) for m in members(g,p))
def walk(g,tp,p,path='',vis=None):
    vis=set() if vis is None else vis
    for t,n,rf,w in members(g,tp):
        pp=path+'/'+n
        if t==1:
            s=tsize(g,rf)
            for i in range(w): yield from walk(g,rf,g.add(p,i*s),pp+('[%d]'%i if w>1 else ''),vis)
        elif t==2:
            q=g.ptr.get(p)
            if q and rf and (q,rf) not in vis: vis.add((q,rf)); yield from walk(g,rf,q,pp,vis)
        elif t==3:
            c=g.U(p); q=g.ptr.get(g.add(p,4))
            if q and c and rf:
                ms=members(g,rf); s=tsize(g,rf)
                if len(ms)==1 and ms[0][0] in FM: yield pp,'arr%d'%ms[0][0],p,(c,q)
                else:
                    for i in range(c): yield from walk(g,rf,g.add(q,i*s),pp+'[%d]'%i,vis)
        elif t==4:
            c=g.U(p); q=g.ptr.get(g.add(p,4))
            for i in range(c if q else 0):
                e=g.ptr.get(g.add(q,4*i))
                if e and (e,rf) not in vis: vis.add((e,rf)); yield from walk(g,rf,e,pp+'[%d]'%i,vis)
        elif t==5:
            a=g.ptr.get(p); b=g.ptr.get(g.add(p,4))
            if a and b: yield from walk(g,a,b,pp,vis)
        elif t==7:
            a=g.ptr.get(p); c=g.U(g.add(p,4)); q=g.ptr.get(g.add(p,8))
            if a and q and c:
                ms=members(g,a); s=tsize(g,a)
                if len(ms)==1 and ms[0][0] in FM: yield pp,'arr%d'%ms[0][0],p,(c,q)
                else:
                    for i in range(c): yield from walk(g,a,g.add(q,i*s),pp+'[%d]'%i,vis)
        elif t==9:
            v=struct.unpack_from('<I3f',g.d,g.abs(p)); yield pp,'trans',p,tuple(round(x,1) for x in v[1:]) if v[0]&1 else (0,0,0)
        elif t==8:
            q=g.ptr.get(p); yield pp,'str',p,g.cstr(q) if q else None
        elif t in FM:
            v=struct.unpack_from('<%d%s'%(w,FM[t]),g.d,g.abs(p)); yield pp,FM[t],p,v[0] if w==1 else v
        p=g.add(p,msize(g,(t,n,rf,w)))
