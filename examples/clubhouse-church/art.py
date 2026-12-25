"""The pictures model.py hangs up, drawn in code: python art.py <outdir>  (rug2.png at the blueprint's proportions, banner.png, clock.png).
The banner and clock are plain stand-ins, not the game's own art."""
import math, sys
from PIL import Image, ImageDraw, ImageFilter
W,H=740,1292
r=Image.new('RGB',(W,H),(74,44,20)); d=ImageDraw.Draw(r)
d.rectangle((16,16,W-16,H-16),fill=(176,128,58)); d.rectangle((58,58,W-58,H-58),fill=(58,28,16)); d.rectangle((70,70,W-70,H-70),fill=(196,152,78))
def dot(x,y):
    d.ellipse((x-14,y-14,x+14,y+14),fill=(110,40,22)); d.ellipse((x-6,y-6,x+6,y+6),fill=(214,172,96))
for k in range(21):
    y=37+k*(H-74)/20; dot(37,y); dot(W-37,y)
for k in range(1,12):
    x=37+k*(W-74)/12; dot(x,37); dot(x,H-37)
for j in range(13):
    for i in range(7):
        x=112+i*(W-224)/6; y=112+j*(H-224)/12
        for s,c in ((36,(110,40,22)),(27,(206,166,92)),(16,(60,34,22)),(7,(206,166,92))): d.polygon([(x+s*(1 if n%2 else .62)*math.cos(n*math.pi/8),y+s*(1 if n%2 else .62)*math.sin(n*math.pi/8)) for n in range(16)],fill=c)
r.filter(ImageFilter.GaussianBlur(.8)).save(sys.argv[1] + '/rug2.png')

b=Image.new('RGB',(960,700),(34,14,10)); d=ImageDraw.Draw(b); G=(196,150,84)
d.rectangle((24,24,936,676),outline=G,width=10); d.ellipse((330,200,630,500),outline=G,width=16)
d.polygon([(480+(118 if n%2==0 else 50)*math.sin(n*math.pi/5),350-(118 if n%2==0 else 50)*math.cos(n*math.pi/5)) for n in range(10)],fill=G)
for x in (120,700): d.line((x,350,x+140,350),fill=G,width=14)
b.filter(ImageFilter.GaussianBlur(1)).save(sys.argv[1]+'/banner.png')
c=Image.new('RGB',(400,400),(8,8,10)); d=ImageDraw.Draw(c); d.ellipse((10,10,390,390),fill=(60,40,24)); d.ellipse((34,34,366,366),fill=(224,214,190))
for n in range(12): a=n*math.pi/6; d.line((200+140*math.sin(a),200-140*math.cos(a),200+158*math.sin(a),200-158*math.cos(a)),fill=(20,20,20),width=8)
d.line((200,200,200,85),fill=(20,20,20),width=8); d.line((200,200,275,235),fill=(20,20,20),width=11); c.save(sys.argv[1]+'/clock.png')
