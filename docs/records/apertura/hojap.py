# hoja de poses sobre el fondo con huellas; sombra suave de contacto solo para verlo. uso: hojap.py salida.png pose...
import os,sys,numpy as np
from PIL import Image, ImageDraw, ImageFilter
O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/')
def escena(n):
    c=Image.open(O+'fondo-10-con-huellas.png').convert('RGB'); p=Image.open(O+n+'.png').convert('RGBA'); x0,y0,x1,y1=p.getchannel('A').point(lambda v:255*(v>120)).getbbox()
    m=Image.new('L',c.size,0); d=ImageDraw.Draw(m); d.ellipse((x0+30,y1-44,x1+20,y1+16),fill=150); c=Image.composite(Image.new('RGB',c.size,(16,9,10)),c,m.filter(ImageFilter.GaussianBlur(13))); c.paste(p,(0,0),p); return c
if __name__=='__main__':
    ns=sys.argv[2:]; H=Image.new('RGB',(448*3,645*((len(ns)+2)//3)))
    for i,n in enumerate(ns): H.paste(escena(n).crop((1500,570,2040,1350)).resize((444,641),1),(448*(i%3),645*(i//3)))
    H.save(sys.argv[1])
