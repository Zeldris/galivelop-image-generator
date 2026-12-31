# P-hrfeqw: recorta cada pose (cielo: distancia de color; tierra: silueta a mano), la iguala en luz a de-pie y la coloca en el lienzo de 2688x1536.
# Suelo: horizonte y=808, pies de de-pie en y=1310; a escala s los pies van a 808+502*s (se aleja hacia el poblado). uso: montap.py [pose...]
import os, sys, glob, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
P=os.path.expanduser('~/.local/share/gvig/projects/tarkor/orders/video/'); O=os.path.expanduser('~/Desktop/images-social/galivelop/Tarkor/2027-01/pendiente/apertura/'); S='/var/tmp/claude-1000/s/179152921972/scratchpad/'
f32=lambda i:np.asarray(i,np.float32); im=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8)); B=ImageFilter.GaussianBlur
g=lambda pts,f,ox,oy,sx,sy:[((x-ox)/f+sx,(y-oy)/f+sy) for x,y in pts]
PAST={'cuerpo':[(634,336),(641,365),(634,372),(628,390),(626,412),(632,420),(628,440),(624,460),(623,480),(625,500),(622,512),(628,530),(632,515),(638,523),(645,508),(655,505),(665,510),(675,512),(685,506),(695,512),(705,512),(715,503),(725,500),(740,505),(755,500),(766,510),(774,510),(782,530),(786,515),(793,508),(795,500),(788,480),(784,450),(780,420),(777,405),(782,407),(785,395),(782,380),(772,370),(766,360),(766,336)],
 'bi':[(598,336),(596,380),(594,420),(594,440),(598,455),(605,465),(615,467),(624,466),(625,460),(617,455),(612,440),(621,450),(624,440),(623,430),(616,412),(618,400),(624,380),(630,355),(636,336)],
 'bd':[(770,336),(775,360),(781,380),(788,400),(792,412),(786,430),(784,445),(785,456),(791,456),(797,440),(800,450),(797,460),(788,466),(786,475),(795,475),(808,465),(815,455),(817,440),(813,420),(814,400),(813,380),(810,360),(808,336)],
 'pi':[(650,495),(650,520),(655,540),(650,560),(650,580),(648,595),(652,620),(655,630),(645,637),(636,648),(640,652),(655,645),(660,650),(664,660),(666,672),(653,682),(653,690),(665,695),(680,700),(692,700),(700,690),(700,675),(697,655),(697,625),(698,600),(692,595),(693,570),(697,545),(698,520),(697,495)],
 'pd':[(712,495),(716,530),(718,550),(714,570),(711,583),(712,600),(702,625),(706,632),(704,645),(708,660),(712,675),(710,695),(713,712),(718,722),(735,728),(745,725),(755,715),(758,700),(753,685),(748,660),(745,642),(755,630),(758,620),(757,600),(763,590),(762,575),(765,555),(762,530),(762,495)]}
ROD={'bi':g([(941,-28),(945,100),(925,200),(903,300),(893,420),(865,490),(843,540),(843,575),(858,605),(870,605),(872,570),(890,535),(912,515),(920,540),(918,566),(934,566),(938,530),(945,495),(942,460),(960,380),(985,300),(1010,200),(1030,130),(1030,60),(1012,-28)],1.83,820,0,520,330),
 'cuerpo':g([(1005,-28),(1018,90),(1025,180),(1050,205),(1052,250),(1010,280),(975,330),(958,390),(965,430),(990,455),(970,500),(985,520),(978,560),(990,600),(1010,622),(1060,630),(1090,640),(1095,670),(1110,700),(1130,712),(1215,712),(1217,690),(1195,660),(1190,632),(1235,634),(1285,634),(1330,640),(1328,690),(1350,706),(1410,713),(1450,700),(1462,670),(1458,630),(1435,570),(1440,500),(1460,380),(1470,270),(1465,180),(1440,90),(1428,-28)],1.83,820,0,520,330)}
MIR={'bi':g([(960,800),(945,900),(925,970),(890,1020),(870,1090),(858,1170),(865,1205),(890,1225),(912,1228),(915,1215),(898,1200),(895,1175),(905,1165),(918,1185),(918,1200),(928,1195),(930,1160),(915,1120),(920,1090),(960,1010),(985,930),(1000,880),(1000,800)],1.65,820,740,490,300),
 'cuerpo':g([(998,800),(1000,880),(998,945),(1030,960),(1022,1010),(1025,1030),(1000,1090),(985,1130),(970,1200),(955,1265),(970,1275),(985,1300),(1005,1330),(1045,1345),(1050,1390),(1065,1415),(1105,1422),(1140,1410),(1140,1370),(1135,1300),(1232,1300),(1225,1350),(1218,1400),(1240,1428),(1290,1428),(1315,1410),(1312,1350),(1330,1330),(1345,1300),(1385,1285),(1375,1230),(1350,1150),(1340,1060),(1300,1010),(1290,960),(1310,900),(1308,800)],1.65,820,740,490,300),
 'bd':g([(1305,800),(1310,880),(1330,960),(1365,1020),(1400,1080),(1415,1120),(1400,1160),(1395,1195),(1405,1200),(1410,1170),(1425,1165),(1428,1200),(1405,1215),(1420,1230),(1450,1225),(1465,1180),(1462,1130),(1445,1090),(1435,1020),(1425,960),(1395,890),(1362,800)],1.65,820,740,490,300)}
# clave, numero, siluetas, y del horizonte, vendas (cajas), escala por figura, escala de distancia, x de los pies en el lienzo
T={'paso-1':('past',2416,PAST,345,[(646,594,700,662),(700,568,764,640)],1.12,.97,1772),'paso-2':('past',2416,PAST,345,[(646,594,700,662),(700,568,764,640)],1.12,.94,1768),
   'de-rodillas':('cayt3',2421,ROD,325,[(600,596,680,672),(766,600,800,672)],.95,.90,1762),'mirando-arriba':('grit2',2417,MIR,342,[(594,600,640,666),(772,600,806,650)],.90,.90,1762)}
def masc(size,pols):
    m=Image.new('L',(size[0]*4,size[1]*4),0); d=ImageDraw.Draw(m)
    for p in pols: d.polygon([(x*4,y*4) for x,y in p],fill=255)
    return f32(m.resize(size,Image.LANCZOS).filter(B(.7)))/255
def capa(k,n,pol,hz,vendas,paso2=False):
    I=Image.open(P+f'{k}/@panorama/attempts/q{n}.raw.png').convert('RGB'); a=f32(I); H,W,_=a.shape
    xs=[x for p in pol.values() for x,_ in p]; x0,x1=int(min(xs))-45,int(max(xs))+45
    fo=np.median(np.concatenate([a[:,x0-150:x0],a[:,x1:x1+150]],1),1)[:,None]          # cielo de cada fila
    d=np.abs(f32(I.filter(B(.6)))-fo).max(-1); ci=np.clip((d-7)/30,0,1); ci[:,:x0]=0; ci[:,x1:]=0
    den=f32(im((ci>.45)*255.).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(9)))/255; ci=np.maximum(ci,den)
    cerca=f32(im((ci>.6)*255.).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(9)))/255; ci*=cerca   # sin motas sueltas de cielo
    y=np.arange(H)[:,None]; arr=np.clip((hz-2-y)/3,0,1)
    if paso2:
        cu=masc((W,H),[pol['cuerpo'],pol['bi'],pol['bd']]); pi=masc((W,H),[pol['pi'],pol['pd']]); eje=1414
        ix=np.clip(eje-np.arange(W),0,W-1); pf=pi[:,ix]; af=a[:,ix]; pf=pf*(y>488); ab=np.maximum(cu,pf); t=(pf*(1-cu))[...,None]; col=a*(1-t)+af*t
    else: ab=masc((W,H),pol.values()); col=a.copy(); eje=None
    for v in vendas:
        if paso2: v=(eje-v[2],v[1],eje-v[0],v[3])
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle(v,fill=255); m=f32(m.filter(B(5)))/255; q=col/np.maximum(col.mean(-1,keepdims=True),1)
        gris=np.clip(1-(q.max(-1)-q.min(-1)-.35)/.25,0,1); m=(m*gris)[...,None]; col=col*(1+.85*m)      # solo la tela, no la piel
    al=ci*arr+ab*(1-arr); m=(arr*np.clip(al,.02,1)+(1-arr))[...,None]; F=np.where(arr[...,None]>.5,np.clip((col-(1-m)*fo)/m,0,255),col)
    return F,np.clip(al,0,1)
if __name__=='__main__':
    dp=f32(Image.open(O+'de-pie.png').convert('RGBA')); w=dp[...,3]>240; mu,sg=dp[w][:,:3].mean(0),dp[w][:,:3].std(0); ys,xs=np.where(w); print('de-pie x',xs.min(),xs.max(),'y',ys.min(),ys.max(),mu.round(),sg.round())
    for nom in sys.argv[1:] or T:
        k,n,pol,hz,ve,f,s,cx=T[nom]; F,al=capa(k,n,pol,hz,ve,nom=='paso-2'); q=al>.95; m0,s0=F[q].mean(0),F[q].std(0)
        F=(F-m0)*(1+(np.clip(.95*sg/s0,.6,1.2)-1))+m0+.85*(mu-m0); yy,xx=np.where(al>.5); z=f*s; box=(xx.min()-6,yy.min()-6,xx.max()+7,yy.max()+7)
        R=Image.fromarray(np.dstack([np.clip(F,0,255),al*255]).astype(np.uint8),'RGBA').crop(box); pre=f32(R); pre[...,:3]*=pre[...,3:]/255; t=(round(R.width*z),round(R.height*z))
        pre=np.dstack([f32(Image.fromarray(pre[...,i],'F').resize(t,Image.LANCZOS)) for i in range(4)]); A=np.clip(pre[...,3:],0,255); co=np.where(A>1,pre[...,:3]/np.maximum(A/255,.004),0)
        co=f32(im(co).filter(ImageFilter.UnsharpMask(1.4,30,2))); L=Image.new('RGBA',(2688,1536),(0,0,0,0)); pie=808+502*s
        X=round(cx-((xx.min()+xx.max())/2-box[0])*z); Y=round(pie-(yy.max()-box[1])*z); L.paste(Image.fromarray(np.dstack([np.clip(co,0,255),A]).astype(np.uint8),'RGBA'),(X,Y)); L.save(O+nom+'.png'); print(nom,'alto',round((yy.max()-yy.min())*z),'pies y',round(pie),m0.round(),s0.round())
