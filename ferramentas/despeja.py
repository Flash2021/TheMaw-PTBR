import sys
from arvore import *
g=GR2(open(sys.argv[1],'rb').read())
for pp,t,p,v in walk(g,g.root_type,g.root_obj):
    if t in('arr16','arr15') and v[0]<20000:
        a=g.abs(v[1]); v=(v[0],g.d[a:a+2*v[0]].decode('utf-16le','replace'))
    print(pp,t,p[1],repr(v)[:4000])
