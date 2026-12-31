"""Bàn cờ tướng, cờ úp, cờ vua của kênh. xq() vẽ cờ tướng/cờ úp, cv() vẽ cờ vua; st = thế cờ, mv = nước vừa đi."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy.ndimage import zoom
from quan import piece
HERE=Path(__file__).parent; FONT=str(HERE/'font')+'/'; Z=2   # Z: vẽ gấp đôi rồi thu nhỏ cho mịn
LECH=0          # studio đẩy phông khổ dọc sang phải bấy nhiêu điểm ảnh để trăng không nằm sau tiêu đề; 0 là đúng ảnh mẫu
def bg(ten,ngang):
    a=Image.open(HERE/f'nen/{ten}_{"ngang" if ngang else "doc"}.png').convert('RGB')
    if ngang: return a.resize((1920*Z,1080*Z),Image.LANCZOS)
    W,H=1080*Z,1920*Z; a=a.resize((int(a.width*H/a.height),H),Image.LANCZOS); x=int(np.clip(a.width*{'co-tuong':.58,'co-up':.44,'co-vua':.56}[ten]-W/2-LECH*Z,0,a.width-W)); return a.crop((x,0,x+W,H))
def rr(w,h,r):
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],r,fill=255); return m
def shadow(img,box,r,blur,al,dy=0,ell=False):
    s=Image.new('L',img.size,0); d=ImageDraw.Draw(s); b=[box[0],box[1]+dy,box[2],box[3]+dy]
    d.ellipse(b,fill=al) if ell else d.rounded_rectangle(b,r,fill=al)
    img.paste((0,0,0),(0,0),s.filter(ImageFilter.GaussianBlur(blur)))
SETUP=[(c,0,p) for c,p in enumerate('RNBAKABNR')]+[(1,2,'C'),(7,2,'C')]+[(c,3,'P') for c in range(0,9,2)]
SERIF='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
BLUR=ImageFilter.GaussianBlur
def fnt(sz):
    for i in range(12):
        f=ImageFont.truetype(SERIF,sz,index=i)
        if 'TC' in f.getname()[0]: return f
def cloudy(w,h,seed):
    r=np.random.default_rng(seed); z=np.zeros((h,w))
    for k,a in((3,1),(7,.6),(18,.32),(60,.16),(220,.12)): z+=a*zoom(r.random((k+3,k+3)),(h/(k+3),w/(k+3)),order=1 if k>50 else 3)[:h,:w]
    return (z-z.mean())/z.std()
def jade(w,h,seed,col=(74,116,106)):
    yy,xx=np.mgrid[0:h,0:w]; v=1.10-.34*np.clip(np.hypot((xx/w-.5)/.72,(yy/h-.42)/.78),0,1)**2
    a=np.array(col,float)[None,None]*((1+.045*cloudy(w,h,seed))*v)[...,None]; return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def goldgrad(w,h):
    yy,xx=np.mgrid[0:h,0:w]; t=.5+.5*np.sin((xx/w*1.6+yy/h*2.2)*np.pi+.4)
    c=np.array((150,98,42),float)+(np.array((250,214,138),float)-np.array((150,98,42),float))*t[...,None]; return Image.fromarray(c.astype('uint8'))
def frame(img,x,y,bw,bh):
    """khung viền vàng nhiều lớp, dùng chung cho cả 3 bàn"""
    shadow(img,[x-24*Z,y-24*Z,x+bw+24*Z,y+bh+24*Z],34*Z,28*Z,225,16*Z)
    for o,r,kind in((22,30,'g'),(17,26,'d'),(13,23,'g'),(10,20,'d')):
        o*=Z; w,h=bw+2*o,bh+2*o; s=goldgrad(w,h) if kind=='g' else Image.new('RGB',(w,h),(22,24,26)); img.paste(s,(x-o,y-o),rr(w,h,r*Z))
def engrave(b,m,dark=(14,36,33),hi=(150,190,176)):
    b.paste(hi,(0,0),ImageChops.offset(m,2*Z,2*Z).point(lambda v:int(v*.75))); b.paste(dark,(0,0),m)
def disc(img,cx,cy,r,face,ink,ch=None,mk=None,ring=None,bong=True,van=None):
    """quân gỗ dày: bóng đổ, cạnh gỗ, mặt vát, hai vòng khắc. bong=False: bỏ bóng; van: mảng vân gỗ cạnh 2r nhân vào mặt quân (studio dùng)"""
    if bong: shadow(img,[cx-r,cy-r,cx+r,cy+r+5*Z],0,6*Z,205,8*Z,True)
    d=ImageDraw.Draw(img)
    for i in range(7*Z,-1,-1):
        t=i/(7*Z); d.ellipse([cx-r,cy-r+i,cx+r,cy+r+i],fill=(int(150-82*t),int(98-60*t),int(52-34*t)))
    n=2*r; yy,xx=(np.mgrid[0:n,0:n]+.5)/r-1; q=np.hypot(xx,yy); L=-(xx*.45+yy*.9)
    wood=np.array((206,152,92),float); fc=np.array(face,float); g=1+.05*L-.05*q**3
    a=np.where((q<.885)[...,None],fc*g[...,None],wood*(1+.30*L)[...,None]); a=np.where(((q>.865)&(q<.90))[...,None],np.array((92,54,26),float)*(1-.4*L)[...,None],a)
    if van is not None: a=a*van[...,None]
    e=Image.new('L',(n,n),0); ImageDraw.Draw(e).ellipse([0,0,n-1,n-1],fill=255); img.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(cx-r,cy-r),e)
    m=Image.new('L',(n,n),0); q2=ImageDraw.Draw(m)
    for k,w in (((.80,2),(.745,1)) if ch else ((.80,8),(.62,2.4))): R=r*k; q2.ellipse([r-R,r-R,r+R,r+R],outline=255,width=int(w*Z*.8))
    if ch: q2.text((r,r-r*.02),ch,font=fnt(int(r*1.12)),fill=255,anchor='mm',stroke_width=1)
    if mk:
        s=int(n*.92); g_=Image.open(mk).resize((s,s),Image.LANCZOS); c=Image.new('L',(s,s),0); ImageDraw.Draw(c).ellipse([s*.12]*2+[s*.88]*2,fill=255); m.paste(255,((n-s)//2,)*2,ImageChops.multiply(g_,c))
    img.paste((255,250,235),(cx-r+Z,cy-r+Z),m.point(lambda v:int(v*.45))); img.paste(ink,(cx-r,cy-r),m)
RED=dict(R='車',N='馬',B='相',A='仕',K='帥',C='炮',P='兵'); BLK=dict(R='車',N='馬',B='象',A='士',K='將',C='砲',P='卒')
CREAM=(250,232,196)
def swords(d,cx,cy,s):
    for k in(1,-1):
        p=lambda a,b:(cx+k*(a*.94-b*.34)*s,cy+(a*.34+b*.94)*s)
        d.line([p(-1,0),p(.52,0)],fill=230,width=int(2.2*Z)); d.line([p(.52,-.13),p(.52,.13)],fill=230,width=int(3*Z)); d.line([p(.52,0),p(.80,0)],fill=230,width=int(4.5*Z)); e=p(.86,0); d.ellipse([e[0]-3*Z,e[1]-3*Z,e[0]+3*Z,e[1]+3*Z],fill=230)
def arrow(img,x,y,X,Y,u,mv,col=(255,226,96)):
    (a,b),(c,e)=mv; p=np.array((x+X(a),y+Y(b)-3*Z)); q=np.array((x+X(c),y+Y(e)-3*Z)); v=(q-p)/np.hypot(*(q-p)); n_=np.array((-v[1],v[0])); L=np.hypot(*(q-p))-u*.60; d=ImageDraw.Draw(img)
    g=Image.new('L',img.size,0); r=u*.55; ImageDraw.Draw(g).ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r+5*Z],fill=235); img.paste(col,(0,0),g.filter(BLUR(6*Z))); d.ellipse([q[0]-u*.50,q[1]-u*.50,q[0]+u*.50,q[1]+u*.50+4*Z],fill=col)
    for w,k in((9,(30,34,30)),(5,col)):
        t=u*.12
        while t<L-u*.12: s0=p+v*t; s1=p+v*min(t+u*.13,L-u*.10); d.line([*s0,*s1],fill=k,width=w*Z); t+=u*.22
        h=[p+v*L,p+v*(L-u*.22)+n_*u*.15,p+v*(L-u*.22)-n_*u*.15]; d.polygon([tuple(i) for i in h],fill=col)
    d.ellipse([p[0]-u*.10,p[1]-u*.10,p[0]+u*.10,p[1]+u*.10],fill=col,outline=(30,34,30),width=2*Z)
def start(up): return {(c,(row if red else 9-row)):(p,red,(not up) or p=='K') for red in(1,0) for c,row,p in SETUP}
def xq(name,up,seed,ngang,BWZ=1008,XY=(36,388),st=None,mv=None):
    img=bg(name,ngang); bw=BWZ*Z; u=bw/9.0; M=.5; bh=int(u*10); x,y=XY[0]*Z,XY[1]*Z; frame(img,x,y,bw,bh); b=jade(bw,bh,seed)
    X=lambda c:(M+c)*u; Y=lambda r:bh-(M+r)*u; m=Image.new('L',(bw,bh),0); d=ImageDraw.Draw(m)
    ln=lambda a,c:d.line([X(a[0]),Y(a[1]),X(c[0]),Y(c[1])],fill=255,width=int(3.6*Z))
    for r in range(10): ln((0,r),(8,r))
    for c in range(9):
        if c in(0,8): ln((c,0),(c,9))
        else: ln((c,0),(c,4)); ln((c,5),(c,9))
    for r0 in(0,7): ln((3,r0),(5,r0+2)); ln((5,r0),(3,r0+2)); [d.line([X(p),Y(r0),X(8-p),Y(r0+2)],fill=255,width=int(4.6*Z)) for p in(3,5)]
    engrave(b,m); g=Image.new('L',(bw,bh),0); d=ImageDraw.Draw(g)
    for c,r in [(1,2),(7,2),(1,7),(7,7)]+[(c,r) for r in(3,6) for c in(0,2,4,6,8)]:
        for sx in(-1,1):
            for sy in(-1,1):
                if 0<=c+sx*.2<=8: d.line([X(c+sx*.22),Y(r+sy*.09),X(c+sx*.09),Y(r+sy*.09),X(c+sx*.09),Y(r+sy*.22)],fill=170,width=int(1.6*Z))
    d.rounded_rectangle([5*Z,5*Z,bw-5*Z,bh-5*Z],10*Z,outline=170,width=int(1.6*Z)); 
    for s in(-1,1): d.line([X(4)+s*(4.11*u),Y(9),X(4)+s*(4.11*u),Y(0)],fill=190,width=int(1.6*Z))
    f=fnt(int(u*.47))
    for t,c in(('楚',1.22),('河',1.92),('漢',6.08),('界',6.78)): d.text((X(c),Y(4.5)),t,font=f,fill=245,anchor='mm')
    swords(d,X(4),Y(4.5),u*.52)
    b.paste((14,34,32),(Z,Z),g.point(lambda v:v//2)); b.paste((232,214,164),(0,0),g); img.paste(b,(x,y),rr(bw,bh,14*Z)); r=int(u*.452); n=0
    st=start(up) if st is None else st
    if mv: arrow(img,x,y,X,Y,u,mv)
    for (c,R),(p,red,open_) in sorted(st.items(),key=lambda k:-k[0][1]):
        cx,cy=int(x+X(c)),int(y+Y(R))-3*Z; n+=1
        if not open_: disc(img,cx,cy,r,CREAM,(178,26,22) if red else (20,26,36))
        else: disc(img,cx,cy,r,CREAM,(168,26,20) if red else (20,28,40),ch=(RED if red else BLK)[p])
    assert n==len(st); return img
def cstart(): return {(c,(row if w else 7-row)):(k,w) for w in(1,0) for row,l in((0,'RNBQKBNR'),(1,'P'*8)) for c,k in enumerate(l)}
def cv(ngang,BWZ=1008,XY=(36,448),st=None,mv=None):
    img=bg('co-vua',ngang); bw=BWZ*Z; u=bw/8; x,y=XY[0]*Z,XY[1]*Z; frame(img,x,y,bw,bw); GR,CM=(92,138,64),(243,242,224); b=Image.new('RGB',(bw,bw),CM); d=ImageDraw.Draw(b)
    for f in range(8):
        for r in range(8):
            if (f+r)%2==0: d.rectangle([f*u,bw-(r+1)*u,(f+1)*u-1,bw-r*u-1],fill=GR)
    for q_ in (mv or ()): f,r=q_; d.rectangle([f*u,bw-(r+1)*u,(f+1)*u-1,bw-r*u-1],fill=(190,196,70) if (f+r)%2==0 else (244,238,128))
    F=ImageFont.truetype(FONT+'BeVietnamPro-SemiBold.ttf',int(u*.17))
    for i in range(8):
        d.text(((i+1)*u-u*.05,bw-u*.062),'abcdefgh'[i],font=F,fill=CM if i%2==0 else GR,anchor='rs'); d.text((u*.05,bw-(i+1)*u+u*.04),str(i+1),font=F,fill=CM if i%2==0 else GR,anchor='lt')
    img.paste(b,(x,y),rr(bw,bw,12*Z)); T=int(u*1.02); n=0
    st=cstart() if st is None else st
    for (c,R),(k,white) in st.items():
        p=piece(k,white,T); px,py=int(x+(c+.5)*u-T/2),int(y+bw-(R+.5)*u-T/2-u*.012); n+=1
        g=16*Z; sh=Image.new('L',(T+2*g,T+2*g),0); sh.paste(p.getchannel('A').point(lambda v:int(v*.38)),(g,g+4*Z)); img.paste((0,0,0),(px-g,py-g),sh.filter(BLUR(4*Z))); img.paste(p,(px,py),p)
    assert n==len(st); return img
