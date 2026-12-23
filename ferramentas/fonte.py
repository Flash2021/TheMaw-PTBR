"""Cria os acentos que faltam nas 3 fontes, montados com as pecas das letras originais do proprio atlas."""
import io,struct
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image
NOVOS={'ã':('a','ñ','n'),'õ':('o','ñ','n'),'ô':('o','ê','e'),'Á':('A','É','E'),'Í':('I','É','E'),'Ó':('O','É','E'),'Ú':('U','É','E'),
       'Â':('A','ê','e'),'Ê':('E','ê','e'),'Ô':('O','ê','e'),'Ã':('A','ñ','n'),'Õ':('O','ñ','n'),'Ç':('C','ç','c')}
def fill(a): # nucleo branco e silhueta (branco+contorno), em 0..1
    al=a[...,3].astype(float)/255; return a[...,:3].max(2).astype(float)/255*al, al
def faixas(l,lim=.25):
    r=[];on=False
    for i,v in enumerate(l>lim):
        if v and not on: s=i
        if not v and on: r.append((s,i))
        on=v
    if on: r.append((s,len(l)))
    return r
def dxt5(px):
    """codifica blocos 4x4 (cinza) - px HxWx4 uint8"""
    H,W=px.shape[:2]; out=bytearray()
    for y in range(0,H,4):
        for x in range(0,W,4):
            b=px[y:y+4,x:x+4].reshape(16,4).astype(int); a=b[:,3]; hi,lo=int(a.max()),int(a.min())
            if hi==lo: ac=bytes([hi,lo])+bytes(6)
            else:
                pal=[hi,lo]+[((7-i)*hi+i*lo)//7 for i in range(1,7)]
                bits=0
                for i in range(16): bits|=min(range(8),key=lambda k:abs(pal[k]-a[i]))<<(3*i)
                ac=bytes([hi,lo])+bits.to_bytes(6,'little')
            vis=a>0; g=b[:,0]; h,l=(int(g[vis].max()),int(g[vis].min())) if vis.any() else (0,0)
            q=lambda v:(v*31+127)//255<<11|(v*63+127)//255<<5|(v*31+127)//255
            c0,c1=q(h),q(l)
            if c0==c1: cc=struct.pack('<HHI',c0,c1,0)
            else:
                pal=[h,l,(2*h+l)//3,(h+2*l)//3]; bits=0
                for i in range(16): bits|=min(range(4),key=lambda k:abs(pal[k]-g[i]))<<(2*i)
                cc=struct.pack('<HHI',c0,c1,bits)
            out+=ac+cc
    return out
def monta(dds,gl):
    """gl: letra -> (u1,v1,u2,v2,off,width,adv). Devolve (dds novo, {letra: metricas})"""
    im=np.array(Image.open(io.BytesIO(dds)).convert('RGBA')); H,W=im.shape[:2]
    cel=lambda c:im[gl[c][1]:gl[c][3],gl[c][0]:gl[c][2]].copy()
    # margem lateral: os recortes originais encostam na tinta; acento pode sair do recorte
    M=6; res={}
    def corpo(c):
        f,a=fill(cel(c)); return np.pad(f,((0,0),(M,M))),np.pad(a,((0,0),(M,M)))
    def peca(let,base,baixo=False):
        f,a=fill(cel(let)); n=faixas(f.max(1))            # linhas com nucleo branco
        fb,_=fill(cel(base)); nb=faixas(fb.max(1))
        if baixo:
            corte=nb[-1][1]; f=f.copy(); a=a.copy(); f[:corte-1]=0; a[:corte-1]=0
            R=2+f.shape[0]//30; dist=distance_transform_edt(f<.5); a[dist>R+.9]=0; f[dist>R+.9]=0; return f,a,corte
        fim=n[0][1]; meio=(n[0][1]+n[1][0]+1)//2          # vao entre acento e letra
        f=f.copy(); a=a.copy(); f[meio:]=0; a[meio:]=0
        R=n[0][0]-np.nonzero(a.max(1)>.5)[0][0]             # grossura do contorno; fora dela e sobra da letra doadora
        dist=distance_transform_edt(f<.5); a[dist>R+.9]=0; f[dist>R+.9]=0
        return f,a,(n[0][0],fim,n[1][0])
    capE=faixas(fill(cel('E'))[0].max(1))[0]; acE=faixas(fill(cel('É'))[0].max(1))
    for c,(b,d,db) in NOVOS.items():
        f,a=corpo(b); pf,pa,inf=peca(d,db,c=='Ç')
        cx=lambda z:(np.nonzero(z.max(0)>.5)[0][[0,-1]].sum())/2
        base_f=f.copy(); dy=0
        if c=='Ç': cb=cx(f); cp=(cx(pf)); 
        else:
            cb=cx(f); cp=cx(pf)
            topo=faixas(f.max(1))[0][0] if b!='i' else 0
            if d=='É': dy=0                                 # ja na altura das maiusculas
            elif c.isupper():
                alvo=topo-(acE[1][0]-acE[0][1])             # mesmo vao do É original
                dy=alvo-inf[1]
            else: dy=topo-inf[2]                            # mesmo vao de ñ/ê sobre a letra
        dx=int(round(cb-cp)); 
        if c=='Ç':
            # cedilha: alinhar como no ç original (posicao relativa ao centro do c)
            ff,_=fill(cel('ç')); fb2,_=fill(cel('c')); dx=int(round(cx(f)-cx(fb2)))
        h,w=f.shape; ys,xs=np.nonzero(pa>0)
        for y,x in zip(ys,xs):
            Y,X=y+dy,x+dx
            if 0<=Y<h and 0<=X<w: f[Y,X]=max(f[Y,X],pf[y,x]); a[Y,X]=max(a[Y,X],pa[y,x])
            elif pf[y,x]>.3: print('  CORTOU',c,Y,X)
        ink=np.nonzero(a.max(0)>.02)[0]; e,di=ink[0],ink[-1]+1; e=min(e,M); di=max(di,w-M)
        f,a=f[:,e:di],a[:,e:di]
        rgb=np.where(a>0,f/np.maximum(a,1e-6),0); px=np.dstack([np.clip(rgb*255,0,255)]*3+[a*255]).round().astype(np.uint8)
        g=gl[b]; res[c]=(px,g[4]-(M-e),g[6])
    # lugar livre: abaixo da ultima linha usada, alinhado a 4
    y0=(max(g[3] for g in gl['_todos'])+7)//4*4; x=4; met={}; d=bytearray(dds); alt=0
    for c,(px,off,adv) in res.items():
        h,w=px.shape[:2]
        if x+w+8>W: x=4; y0+=(h+11)//4*4
        W4=(w+2+3)//4*4+4; H4=(h+2+3)//4*4+4; bl=np.zeros((H4,W4,4),np.uint8); bl[1:1+h,1:1+w]=px
        assert y0+H4<=H and not im[y0:y0+H4,x:x+W4,3].any(), (c,x,y0)
        enc=dxt5(bl)
        for r in range(H4//4):
            o=128+((y0//4+r)*(W//4)+x//4)*16; d[o:o+W4*4]=enc[r*W4*4:(r+1)*W4*4]
        met[c]=(x+1,y0+1,x+1+w,y0+1+h,off,w,adv); x+=W4+4
    return bytes(d),met
