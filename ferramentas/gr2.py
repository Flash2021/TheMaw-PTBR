"""Leitor de GR2 (Granny 32 bits, sem compressao): secoes, ponteiros e arvore de tipos."""
import struct,sys,zlib
class GR2:
    def __init__(s,d):
        s.d=d; u=lambda o,n=1: struct.unpack_from('<%dI'%n,d,o)
        s.u=u
        s.hsize,s.hfmt=u(16,2)
        s.ver,s.total,s.crc,s.secoff,s.nsec=u(32,5)
        s.root_type=u(52,2); s.root_obj=u(60,2)
        s.sec=[u(32+s.secoff+44*i,11) for i in range(s.nsec)]
        s.ptr={}
        for i,x in enumerate(s.sec):
            for k in range(x[8]):
                f,ts,to=u(x[7]+12*k,3); s.ptr[(i,f)]=(ts,to)
    def abs(s,p): return s.sec[p[0]][1]+p[1]
    def U(s,p): return s.u(s.abs(p))[0]
    def cstr(s,p):
        a=s.abs(p); return s.d[a:s.d.index(b'\0',a)].decode('latin1')
    def add(s,p,n): return (p[0],p[1]+n)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); g=GR2(d)
    print('ver',g.ver,'total',g.total,len(d),'crc',hex(g.crc),'calc',hex(zlib.crc32(d[32+g.secoff+44*g.nsec:])),hex(zlib.crc32(d[g.hsize:])),'hsize',g.hsize)
    print('type',g.root_type,'obj',g.root_obj)
    for x in g.sec: print(x)
    def types(p,ind=0,seen=()):
        if p in seen or ind>6: return
        while True:
            t=g.U(p)
            if t==0: break
            nm=g.ptr.get(g.add(p,4)); rf=g.ptr.get(g.add(p,8)); w=g.U(g.add(p,12))
            print('  '*ind,t,g.cstr(nm) if nm else None,'arr',w)
            if rf: types(rf,ind+1,seen+(p,))
            p=g.add(p,32)
    types(g.root_type)
