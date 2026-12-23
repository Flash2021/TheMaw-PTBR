"""Imagens do instalador com a arte do proprio jogo (icone.ico e creditos.bmp sao os mesmos de todos os projetos)."""
import io
from PIL import Image
t=lambda n:Image.open(io.BytesIO(open('bruto/textures/'+n,'rb').read())).convert('RGBA')
f=t('upsell').convert('RGB'); h=f.height; w=h*410//785; c=f.crop((230,0,230+w,h)).resize((410,785),3).convert('RGBA')
l=t('MawLogo'); l=l.crop(l.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox()); l=l.resize((380,380*l.height//l.width),3); c.alpha_composite(l,(15,70)); c.convert('RGB').save('instalador/imagens/wizard.bmp')
q=t('Frank_and_Maw_LARGE'); b=Image.new('RGBA',q.size,'white'); b.alpha_composite(q); b.convert('RGB').resize((138,138),3).save('instalador/imagens/wizard_pequena.bmp')
