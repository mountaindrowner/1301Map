import os,json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
# key:(dir,label,year,(cx,cy,h))  crop to 9:16 around Samson
T={
"solomon":("img","Solomon J. Solomon","1887",(.40,.5,.97)),"film1":("img","“Samson and Delilah” film","1949",(.52,.5,1)),"rubenslion":("img","Peter Paul Rubens","",(.60,.47,.88)),"dorelion":("img","Gustave Doré","1866",(.62,.64,.46)),
"reni":("img","Guido Reni","1611",(.5,.5,1)),"doredeath":("img","Gustave Doré","1866",(.56,.5,.42)),"dorejaw":("skip","Gustave Doré","1866",(.5,.4,.9)),"rubensdel":("img","Peter Paul Rubens","c. 1610",(.55,.70,.60)),"rembrandt":("img","Rembrandt","1636",(.5,.5,1)),"bloch":("img","Carl Bloch","1863",(.63,.56,.40)),"doregates":("skip","Gustave Doré","1866",(.5,.5,1)),"film2":("img","“Samson and Delilah” film","1949",(.55,.6,.8)),"carolsfeld":("img","Schnorr von Carolsfeld","1860",(.5,.45,.86)),
"guercino":("met","Guercino","1619",(.545,.5,.98)),"lion17":("met","Bronze statuette","17th c.",(.5,.52,.92)),"dalzlion":("met","Frederic Leighton","1881",(.52,.5,.93)),"burgkmair":("met","Hans Burgkmair","1515",(.5,.5,.95)),"michel":("met","After Michelangelo","c. 1550",(.5,.33,.5)),"mill":("met","Frederic Leighton","1881",(.7,.53,.88)),"braeu":("met","Nicolaes Braeu","1597",(.52,.42,.66)),"matham":("met","Jacob Matham, after Rubens","",(.44,.5,.86)),"torre":("met","Flaminio Torre","c. 1650",(.47,.37,.6)),"durer":("met","Albrecht Dürer","1497",(.48,.6,.74)),"gates":("met","Frederic Leighton","1881",(.5,.5,.95)),"massys":("met","Cornelis Massys","1549",(.485,.5,.37)),"bellange":("met","Jacques Bellange","c. 1600",(.5,.47,.88)),"guercino2":("met","Guercino, study","1619",(.68,.5,.95)),"cranach":("met","Lucas Cranach","1529",(.58,.64,.7)),"monaco":("met","Pietro Monaco","1730s",(.3,.42,.62))}
def tone(a,med=.38):
    g=a@[.3,.59,.11];lo,hi=np.percentile(g,[1.5,98.5]);a=np.clip((a-lo)/(hi-lo),0,1);g=a@[.3,.59,.11]
    lo_,hi_=.3,4.
    for _ in range(18):                       # match mean brightness so the flicker doesn't strobe
        k=(lo_*hi_)**.5;m=(g**k).mean();lo_,hi_=(k,hi_) if m>med else (lo_,k)
    return np.clip(a**k,0,1)
meta={}
for k,(d,lab,yr,(cx,cy,h)) in T.items():
    p=f"dl/{d}/{k}.jpg"
    if not os.path.exists(p):continue
    im=Image.open(p).convert("RGB");W,H=im.size;ch=h*H;cw=ch*9/16
    if cw>W:cw=W*.99;ch=cw*16/9
    x=min(max(cx*W-cw/2,0),W-cw);y=min(max(cy*H-ch/2,0),H-ch)
    c=im.resize((1080,1920),Image.LANCZOS,box=(x,y,x+cw,y+ch)).filter(ImageFilter.UnsharpMask(2,70,2))
    a=(np.asarray(im.resize((1080,1920),Image.LANCZOS,box=(x,y,x+cw,y+ch))).astype(float)/255)*1.12 if k.startswith('film') else tone(np.asarray(c).astype(float)/255);a=np.clip(a,0,1);Image.fromarray((a*255).astype('uint8')).save(f"img/{k}.jpg",quality=92)
    t=im.copy()
    if k=="massys":t=t.crop((int(.21*W),int(.29*H),int(.72*W),int(.72*H)))
    q={"solomon":(0,0,.78,1),"rubensdel":(.33,.15,1,1),"bloch":(.0,0,1,.56),"matham":(.0,.1,.66,1),"carolsfeld":(.02,.02,.98,.88)}.get(k)
    if q:t=t.crop((int(q[0]*W),int(q[1]*H),int(q[2]*W),int(q[3]*H)))
    t.thumbnail((520,800));t.save(f"img/{k}_t.jpg",quality=88);meta[k]=dict(l=lab,y=yr,w=t.width,h=t.height)
json.dump(meta,open("img/meta.json","w"));open("src/meta.js","w").write("const META="+json.dumps(meta))
def red(src,box,out,pc=52):                         # box = cx,cy,h of source
    im=Image.open(src).convert("RGB");W,H=im.size;cx,cy,h=box;ch=h*H;cw=ch*9/16;x=min(max(cx*W-cw/2,0),W-cw);y=min(max(cy*H-ch/2,0),H-ch)
    c=im.resize((1080,1920),Image.LANCZOS,box=(x,y,x+cw,y+ch)).filter(ImageFilter.GaussianBlur(1.5));g=np.asarray(c.convert("L")).astype(float)/255
    lo,hi=np.percentile(g,[3,97]);g=np.clip((g-lo)/(hi-lo),0,1);t=np.percentile(g,pc);s=(1/(1+np.exp(-(g-t)*13)))[...,None]
    r=np.array([11,10,9])*(1-s)+np.array([255,43,23])*s;Image.fromarray(r.astype('uint8')).save(f"img/{out}.jpg",quality=92)
red("dl/met/michel.jpg",(.42,.24,.30),"r_arms");red("dl/met/lion17.jpg",(.50,.40,.36),"r_chest");red("dl/met/guercino.jpg",(.575,.45,.50),"r_back",64)
# bronze: Samson only -> hole
im=Image.open("dl/met/lion17.jpg").convert("RGB");W,H=im.size;s=W/700
poly=[(215,150),(222,112),(300,102),(352,150),(342,188),(385,190),(425,205),(440,270),(480,305),(520,370),(578,385),(582,425),(515,410),(470,365),(415,325),(418,345),(400,385),(420,430),(440,480),(425,508),(385,500),(330,455),(285,440),(215,440),(212,415),(262,392),(300,400),(300,365),(268,335),(255,250),(270,205),(228,206),(215,165)]
P=Image.new("L",(W,H),0);ImageDraw.Draw(P).polygon([(x*s,y*s) for x,y in poly],fill=255)
g=np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(3))).astype(float)
bgm=np.minimum(g[:, :60].mean(1),g[:, -60:].mean(1))[:,None]
fig=(g<bgm*.8);from scipy import ndimage as nd
fig=nd.binary_fill_holes(nd.binary_closing(fig,iterations=14));M=Image.fromarray(((np.asarray(P)>0)&fig).astype('uint8')*255).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)).point(lambda v:255 if v>150 else (0 if v<100 else int((v-100)*5.1))) 
ch=.92*H;cw=ch*9/16;x=W/2-cw/2;y=.52*H-ch/2
m=M.resize((1080,1920),Image.LANCZOS,box=(x,max(0,y),x+cw,max(0,y)+ch));o=Image.new("RGBA",(1080,1920),(241,235,223,0));o.putalpha(m);o.save("img/hole.png")
b=Image.open("img/lion17.jpg").convert("RGBA");b.alpha_composite(o);S=Image.new("RGB",(4*360+10,640));[S.paste(i.convert("RGB").resize((355,632)),(j*361,0)) for j,i in enumerate([Image.open("img/r_arms.jpg"),Image.open("img/r_chest.jpg"),Image.open("img/r_back.jpg"),b])];S.save("look2.png")
ks=list(meta);S=Image.new("RGB",(8*250,((len(ks)+7)//8)*450))
for i,k in enumerate(ks):
    t=Image.open(f"img/{k}.jpg").resize((246,437));S.paste(t,(i%8*250,i//8*450));ImageDraw.Draw(S).text((i%8*250+4,i//8*450+4),k,fill="red")
S.save("look3.png");print(len(ks))
