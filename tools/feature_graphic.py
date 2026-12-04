from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'store-assets'
im=Image.new('RGB',(1024,500),'#733e2d')
icon=Image.open(p/'icon.png').convert('RGBA').resize((260,260),Image.Resampling.LANCZOS)
im.paste(icon,(100,120),icon)
d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((390,174),'Apologists',font=ImageFont.truetype(bold,64),fill='#f1d7a8')
d.text((394,260),'Апологети',font=ImageFont.truetype(font,42),fill='#f1d7a8')
im.save(p/'feature-graphic.png')
