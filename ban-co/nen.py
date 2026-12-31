"""Vẽ phông nền trăng núi kiếm hiệp cho 3 loại cờ, khổ dọc và khổ ngang. Chạy: python3 nen.py"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
DIR=Path(__file__).parent/'nen'
DOC=(.285,.33,.93,.97,1.02); NG=(.40,.50,.90,.96,1.03)   # độ cao 5 lớp núi
THANH=((250,90,150,1),(390,60,210,1),(520,130,110,0),(640,46,260,1),(1130,54,230,1),(1260,120,120,0),(1385,80,185,1))   # thành trì Tây Vực
def fbm1(n,rng,o=7,base=3,p=.5):
    y=np.zeros(n)
    for k in range(o):
        m=base*2**k+2; y+=np.interp(np.linspace(0,m-1.001,n),np.arange(m),rng.random(m))*p**k
    y-=y.min(); return y/y.max()
def fbm2(h,w,rng,ay=1,ax=1,o=6):
    z=np.zeros((h,w))
    for k in range(o):
        a,b=max(2,int(3*ay*2**k)),max(2,int(3*ax*2**k)); g=rng.random((a+2,b+2))
        z+=zoom(g,(h/(a+2),w/(b+2)),order=3)[:h,:w]*.5**k
    z-=z.min(); return z/z.max()
def lerp(a,b,t): return a+(b-a)*t
BH=1600
def paint(name,seed,BW,sky0,sky1,mist,dark,moon,mc,mr,kind):
    rng=np.random.default_rng(seed); yy,xx=np.mgrid[0:BH,0:BW]; t=(yy/BH)[...,None]
    img=lerp(np.array(sky0,float),np.array(sky1,float),np.clip(t*1.5,0,1))
    r=np.hypot(xx-moon[0],yy-moon[1]); mcol=np.array(mc,float)
    img+=mcol*(np.exp(-(r/(mr*2.6))**1.1)*.45)[...,None]
    disc=np.clip((mr-r)/3,0,1)[...,None]; tx=fbm2(BH,BW,rng,3,3)
    img=lerp(img,mcol*(.80+.30*tx[...,None]),disc)
    cl=fbm2(BH,BW,rng,2.2,.6); img=lerp(img,np.array(mist,float),(np.clip(cl-.52,0,1)*1.1)[...,None])
    L=5
    for i in range(L):
        k=i/(L-1); base=(NG if BW>BH else DOC)[i]*BH
        if kind=='sand': ridge=base-gaussian_filter(fbm1(BW,rng,4,2),30)*BH*(.05,.06,.10,.09,.07)[i]
        else:
            n=fbm1(BW,rng,8,3+i); sp=np.clip(fbm1(BW,rng,6,4+i,.55)-.45,0,1)**1.25; ridge=base-(n*(.05,.05,.07,.07,.06)[i]+sp*(.42,.30,.22,.20,.15)[i])*BH
        col=lerp(np.array(mist,float)*.72,np.array(dark,float),k**.8)
        if kind=='sand' and i==2:   # thành trì Tây Vực
            for cx,w,h,dome in THANH if BW<=BH else [(c+1380,*r) for c,*r in THANH]:
                x0=np.arange(BW); top=np.full(BW,1e9); m=np.abs(x0-cx)<=w/2; top[m]=base-h*.45-40
                if dome: u=np.abs(x0-cx)/(w*.56); mm=u<1; top[mm]=np.minimum(top[mm],base-h*.45-40-w*.62*np.sqrt(1-u[mm]**2)-26*np.exp(-(u[mm]/.10)**2)*1.5)
                else: top[m]-=np.where((x0[m]//14)%2==0,13,0)
                ridge=np.minimum(ridge,top)
        a=np.clip((yy-ridge[None,:])/2.2,0,1); depth=np.clip((yy-gaussian_filter(ridge,45)[None,:])/(BH*lerp(.24,.32,k)),0,1)
        tex=fbm2(BH,BW,rng,7,5)*.35+.82
        body=lerp(col[None,None]*tex[...,None],np.array(mist,float)[None,None],(depth**1.4*.92)[...,None])
        img=lerp(img,body,a[...,None])
    fog=fbm2(BH,BW,rng,3,.8); g=np.exp(-((yy/BH-.60)/.22)**2)*(.35+.4*fog); img=lerp(img,np.array(mist,float),(g*.85)[...,None])
    Image.fromarray(np.clip(img,0,255).astype('uint8')).save(DIR/f'{name}_{"ngang" if BW>BH else "doc"}.png')
if __name__=='__main__':
    paint('co-tuong',11,1600,(8,16,40),(38,66,104),(104,136,166),(9,17,30),(1120,165),(255,240,205),88,'peak')
    paint('co-up',23,1600,(20,4,18),(88,16,30),(140,58,62),(16,5,12),(470,165),(255,120,80),92,'peak2')
    paint('co-vua',5,1600,(18,22,58),(196,104,62),(226,160,108),(58,28,26),(1090,150),(255,226,170),80,'sand')
    paint('co-tuong',11,2844,(8,16,40),(38,66,104),(104,136,166),(9,17,30),(-900,205),(255,240,205),135,'peak')
    paint('co-up',23,2844,(20,4,18),(88,16,30),(140,58,62),(16,5,12),(-900,205),(255,120,80),135,'peak2')
    paint('co-vua',5,2844,(18,22,58),(196,104,62),(226,160,108),(58,28,26),(-900,205),(255,226,170),130,'sand')
