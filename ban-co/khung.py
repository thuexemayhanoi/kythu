"""Bố cục video ngang: bàn cờ ở giữa, thông tin hai kỳ thủ hai bên. play() đi quân và kiểm tra luật."""
import re
import pyffish as pf
from ban import *
TT=lambda z:ImageFont.truetype(FONT+'Charm-Bold.ttf',int(z*Z)); B=lambda z:ImageFont.truetype(FONT+'BeVietnamPro-SemiBold.ttf',int(z*Z)); R_=lambda z:ImageFont.truetype(FONT+'BeVietnamPro-Medium.ttf',int(z*Z))
GOLD=(244,212,142); WHT=(250,244,230)
def fit(d,t,F,z,w):
    while d.textlength(t,font=F(z))>w*Z: z-=1
    return F(z)
def pan(img,x0,y0,x1,y1,tint,al=.80,on=False):
    a,b,c_,e=[v*Z for v in(x0,y0,x1,y1)]; shadow(img,[a,b,c_,e],20*Z,14*Z,160,6*Z); c=img.crop((a,b,c_,e)).filter(BLUR(8*Z)); img.paste(Image.blend(c,Image.new('RGB',c.size,tint),al),(a,b),rr(c_-a,e-b,18*Z)); d=ImageDraw.Draw(img)
    d.rounded_rectangle([a,b,c_,e],18*Z,outline=(250,210,120) if on else (150,122,76),width=(4 if on else 2)*Z); d.rounded_rectangle([a+8*Z,b+8*Z,c_-8*Z,e-8*Z],12*Z,outline=(104,86,58),width=Z)
def div(d,cx,y,w):
    d.line([(cx-w)*Z,y*Z,(cx+w)*Z,y*Z],fill=(170,138,84),width=Z); d.polygon([(cx*Z,(y-6)*Z),((cx+9)*Z,y*Z),(cx*Z,(y+6)*Z),((cx-9)*Z,y*Z)],fill=GOLD)
def side(img,x0,x1,p):
    cx=(x0+x1)//2; w=x1-x0; pan(img,x0,28,x1,1052,p['tint'],on=p['on']); d=ImageDraw.Draw(img); T=lambda y,t,f,c:d.text((cx*Z,y*Z),t,font=f,fill=c,anchor='mm')
    T(84,p['head'],fit(d,p['head'],TT,44,w-50),GOLD); div(d,cx,130,w//2-36); my=342; g=Image.new('L',img.size,0); ImageDraw.Draw(g).ellipse([(cx-165)*Z,(my-165)*Z,(cx+165)*Z,(my+165)*Z],fill=120); img.paste(p['glow'],(0,0),g.filter(BLUR(26*Z))); d=ImageDraw.Draw(img)
    for r,k in((168,2),(158,1),(140,1)): d.ellipse([(cx-r)*Z,(my-r)*Z,(cx+r)*Z,(my+r)*Z],outline=GOLD if r==168 else (176,150,104),width=k*Z)
    for i in range(72):
        t=i*np.pi/36; a,b=(141,157) if i%6==0 else (150,157); d.line([(cx+a*np.cos(t))*Z,(my+a*np.sin(t))*Z,(cx+b*np.cos(t))*Z,(my+b*np.sin(t))*Z],fill=(200,172,116),width=Z)
    p['fig'](img,cx,my); d=ImageDraw.Draw(img)
    T(572,p['name'],fit(d,p['name'],TT,76,w-60),p['col']); T(660,p['side'],B(26),WHT); div(d,cx,700,w//2-36); T(746,'Nước vừa đi',B(25),GOLD); T(802,p['move'],fit(d,p['move'],B,42,w-50),WHT); p.get('note') and T(852,p['note'],R_(28),(222,206,170)); div(d,cx,900,w//2-36)
    d.text(((x0+36)*Z,970*Z),'Đã bắt',font=B(25),fill=GOLD,anchor='lm')
    if p['cap']:
        for i,f in enumerate(p['cap']): f(img,x0+170+i*64,968)
    else: d.text(((x0+146)*Z,970*Z),'chưa có',font=R_(27),fill=(190,186,176),anchor='lm')
def big(ch,red): return lambda im,cx,cy:disc(im,cx*Z,(cy-5)*Z,112*Z,CREAM,(168,26,20) if red else (20,28,40),ch=ch)
def mini(ch,red): return lambda im,cx,cy:disc(im,cx*Z,cy*Z,28*Z,CREAM,(168,26,20) if red else (20,28,40),ch=ch)
def king(w):
    def f(im,cx,cy): p=piece('K',w,250*Z); im.paste(p,((cx-125)*Z,(cy-127)*Z),p)
    return f
def play(moves,up=False):
    """đi quân theo danh sách nước, máy kiểm tra luật từng nước"""
    st=start(up); v='xiangqi'; fen=pf.start_fen(v); done=[]
    for m in moves:
        assert m in pf.legal_moves(v,fen,done),m; done.append(m); k=re.match(r'([a-i])(\d+)([a-i])(\d+)',m).groups(); a=(ord(k[0])-97,int(k[1])-1); b=(ord(k[2])-97,int(k[3])-1); st[b]=st.pop(a)
    return st,(a,b)
