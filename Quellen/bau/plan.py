
import json,sys
from PIL import Image,ImageDraw
t=json.load(open(sys.argv[1]+'/netz.json')); S=22
xs=[p[0] for q in t for p in q]; zs=[p[2] for q in t for p in q]; ys=[p[1] for q in t for p in q]
x0,z0=min(xs)-1,min(zs)-1; im=Image.new('RGB',(int((max(xs)-x0+1)*S),int((max(zs)-z0+1)*S)),'black'); d=ImageDraw.Draw(im); a,b=min(ys),max(ys)
for q in t:
    h=sum(p[1] for p in q)/len(q); k=(h-a)/(b-a+1e-6); d.polygon([((p[0]-x0)*S,(p[2]-z0)*S) for p in q],fill=(int(60+190*k),90,int(250-190*k)),outline='gray')
for x in range(int(x0)//5*5,int(max(xs))+5,5): d.text(((x-x0)*S,2),str(x),fill='yellow')
for z in range(int(z0)//5*5,int(max(zs))+5,5): d.text((2,(z-z0)*S),str(z),fill='yellow')
print('Hoehe',a,b,im.size); im.save('/var/home/cornichon/Downloads/minigame/Quellen/bau/work/netz.png')