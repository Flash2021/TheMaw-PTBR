"""Constantes de texto dos .lua compilados (Lua 5.1, 32 bits)."""
import struct,sys,glob
def consts(d):
    p=12; out=[]
    def I():
        nonlocal p; v=struct.unpack_from('<I',d,p)[0]; p+=4; return v
    def S():
        nonlocal p; n=I(); s=d[p:p+n-1] if n else b''; p+=n; return s.decode('latin1')
    ns=d[10]
    def F(par):
        nonlocal p
        S(); I(); I(); p+=4; n=I(); p+=4*n
        for _ in range(I()):
            t=d[p]; p+=1
            if t==1: p+=1
            elif t==3: p+=ns
            elif t==4: o=p; out.append((o,S()))
        for _ in range(I()): F(0)
        n=I(); p+=4*n
        for _ in range(I()): S(); I(); I()
        for _ in range(I()): S()
    F(0); return out
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=open(f,'rb').read(); print('==',f,d[:12].hex())
        try: print([s for _,s in consts(d)])
        except Exception as e: print('ERRO',e)
