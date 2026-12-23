"""Folhas de contato de todas as texturas (DDS)."""
import os,sys,io
from PIL import Image,ImageDraw
src,dst=sys.argv[1:3]; fs=sorted(os.listdir(src),key=str.lower)
W,H,C,R=200,200,9,6; pg=0; bad=[]
fs=[f for f in fs if not f.lower().endswith(('_normal','_illum'))]
for k in range(0,len(fs),C*R):
    S=Image.new('RGB',(W*C,(H+14)*R),(90,90,120)); D=ImageDraw.Draw(S)
    for i,f in enumerate(fs[k:k+C*R]):
        x,y=i%C*W,i//C*(H+14)
        try:
            m=Image.open(io.BytesIO(open(os.path.join(src,f),'rb').read())); t=str(m.size); m=m.convert('RGBA'); m.thumbnail((W-4,H-4)); S.paste(m,(x+2,y),m)
        except Exception as e: bad.append((f,str(e))); t='ERRO'
        D.text((x+2,y+H-2),f[:24]+t.replace(' ',''),fill='white')
    S.save(f'{dst}/f{pg}.png'); pg+=1
print(pg,len(fs),bad)
