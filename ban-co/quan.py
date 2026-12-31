"""Bộ quân cờ vua tự vẽ (vector -> ảnh)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
K=12; N=100*K
def cr(p,n=14,closed=False):
    p=np.array(p,float); q=np.vstack([p[-1],p,p[0],p[1]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(x) for x in o]+([] if closed else [tuple(p[-1])])
S=lambda p:[(x*K,y*K) for x,y in p]
mir=lambda h:h+[(100-x,y) for x,y in reversed(h)]
def make(k):
    m=Image.new('L',(N,N),0); d=ImageDraw.Draw(m); det=Image.new('L',(N,N),0); e=ImageDraw.Draw(det)
    P=lambda p:d.polygon(S(p),fill=255); C=lambda x,y,r:d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=255); RR=lambda a,b,c,f,r:d.rounded_rectangle([a*K,b*K,c*K,f*K],r*K,fill=255)
    LN=lambda p,w=1.5:e.line(S(p),fill=255,width=int(w*K),joint='curve'); w={'P':25,'R':29,'N':29,'B':28,'Q':30,'K':30}[k]
    RR(50-w,82,50+w,92,3.2); LN([(50-w+3,82),(50+w-3,82)])
    if k!='P': P(mir(cr([(50-w+4,82.5),(50-w+6,78),(50-w+9,74)]))); LN([(50-w+9,74),(50+w-9,74)])
    if k=='P':
        P(mir(cr([(31,82.5),(36,73),(42,64),(43.5,52)]))); RR(35,47,65,54,3.2); C(50,33,15.5); LN([(39,54),(61,54)]); LN([(41,47),(59,47)])
    if k=='R':
        P(mir([(33,74.5),(37,44)])); P(mir([(37,45),(28,37),(28,19)])); 
        for a in(37.2,54.8): d.rectangle([a*K,0,(a+8)*K,26*K],fill=0)
        LN([(37,45),(63,45)]); LN([(28,35.5),(72,35.5)])
    if k=='B':
        P(mir(cr([(36,74.5),(41,68),(43.5,60)]))); RR(33.5,54,66.5,61,3.2); P(mir(cr([(39,55),(33.5,47),(34.5,36),(41,26),(50,17.5)]))); C(50,14,5.4)
        LN([(37,54),(63,54)]); LN([(42,61),(58,61)]); LN([(50,30),(50,45)],3); LN([(43.5,36.5),(56.5,36.5)],3)
    if k=='Q':
        P(mir([(31,74.5),(19,37),(34,52),(35.5,28),(45,49),(50,24)])); 
        for x,y in((18,35),(35,25.5),(50,21),(65,25.5),(82,35)): C(x,y,5.2)
        LN(cr([(29.6,67),(40,64.5),(50,64),(60,64.5),(70.4,67)])); 
        for x in(38,50,62): e.ellipse([(x-1.9)*K,(69.3-1.9)*K,(x+1.9)*K,(69.3+1.9)*K],fill=255)
    if k=='K':
        P(mir([(31,74.5),(24,45)]+cr([(24,45),(30,37),(40,33),(50,32)]))); RR(47,9,53,34,1.6); RR(40.5,14.5,59.5,20.5,1.6)
        LN(cr([(29,66),(40,63.5),(50,63),(60,63.5),(71,66)])); LN(cr([(50,33),(44,40),(41,50),(41,63.4)])); LN(cr([(50,33),(56,40),(59,50),(59,63.4)])); LN([(47,32.6),(53,32.6)])
    if k=='N':
        P(cr([(30,75),(31,67),(36,59),(44,51)])+cr([(44,51),(38,52),(33,56),(28,60),(22,58),(17,51),(20,44),(28,34),(33,25),(39,19)])+[(41,8)]+cr([(48,16),(58,18),(68,27),(75,42),(76,58),(72,75)]))
        e.ellipse([33*K,29*K,38.4*K,34.4*K],fill=255); LN([(23,50),(25.6,48.4)],2.4); LN(cr([(47,20),(58,27),(65,40),(66.5,56),(64,71)]),2); LN(cr([(27,59.4),(31.5,55),(34,51)]),1.5)
        LN(cr([(44,51),(49,47),(51,41)]),1.7)
    return m,det
CACHE={}
def piece(k,white,T):
    """ảnh RGBA cạnh T"""
    if (k,white,T) in CACHE: return CACHE[k,white,T]
    m,det=make(k); m=m.filter(ImageFilter.GaussianBlur(K*.45)).point(lambda v:255 if v>127 else 0); out=m.filter(ImageFilter.GaussianBlur(K*1.25)).point(lambda v:255 if v>14 else 0)
    yy,xx=np.mgrid[0:N,0:N]/N; f=np.array((255,254,248) if white else (58,60,64),float); a=np.repeat(f[None,None],N,0).repeat(N,1)
    sh=np.array(ImageChops.subtract(m,ImageChops.offset(m,-int(6.5*K),-int(2*K))).filter(ImageFilter.GaussianBlur(K*1.3)))/255.
    hi=np.array(ImageChops.subtract(m,ImageChops.offset(m,int(2.6*K),int(1.6*K))).filter(ImageFilter.GaussianBlur(K*.7)))/255.
    a=a*(1-(.17 if white else .42)*sh[...,None])
    if not white: a=a+(np.array((132,136,142))-a)*(.75*hi)[...,None]
    ln=(np.array(ImageChops.multiply(det.filter(ImageFilter.GaussianBlur(K*.2)),m))/255.)[...,None]; a=a*(1-ln)+np.array((40,40,42) if white else (150,154,160),float)*ln
    r=Image.new('RGB',(N,N),(26,26,28) if white else (14,14,16)); r.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(0,0),m); r.putalpha(out); CACHE[k,white,T]=r.resize((T,T),Image.LANCZOS); return CACHE[k,white,T]
