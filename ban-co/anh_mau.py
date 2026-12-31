"""Xuất 6 ảnh mẫu: 3 dọc 1080x1920, 3 ngang 1920x1080. Chạy: python3 anh_mau.py"""
import chess
from khung import *
RT,BT=(52,14,18),(9,20,34); RC,BC=(255,150,120),(150,222,236)
st,mv=play(['h3e3','h10i8','e3e7']); A=xq('co-tuong',0,1,1,882,(519,50),st,mv)
side(A,24,456,dict(head='Cờ tướng · Hiệp 2',tint=RT,glow=(190,50,36),fig=big('帥',1),name='Hồng Soái',col=RC,side='Quân đỏ',move='Pháo 5 tiến 4',note='Bắt Tốt giữa',cap=[mini('卒',0)],on=True))
side(A,1464,1896,dict(head='Điệp Lãng Xuyên Tâm',tint=BT,glow=(50,120,160),fig=big('將',0),name='Hắc Tướng',col=BC,side='Quân đen',move='Mã 8 tiến 9',cap=[],on=False))
st,mv=play(['h3e3'],True); st[mv[1]]=('R',1,True); U=xq('co-up',1,2,1,882,(519,50),st,mv)
side(U,24,456,dict(head='Cờ úp · Hiệp 1',tint=RT,glow=(190,50,36),fig=big('帥',1),name='Hồng Soái',col=RC,side='Quân đỏ',move='Pháo 2 bình 5',note='Lật ra Xe',cap=[],on=True))
side(U,1464,1896,dict(head='Thiên Diện Loạn Chiến',tint=BT,glow=(50,120,160),fig=big('將',0),name='Hắc Tướng',col=BC,side='Quân đen',move='Chưa đi',cap=[],on=False))
bd=chess.Board(); [bd.push_san(m) for m in('e4','e5','Qh5')]
st={(chess.square_file(q),chess.square_rank(q)):(p.symbol().upper(),int(p.color)) for q,p in bd.piece_map().items()}; V=cv(1,920,(500,80),st,((3,0),(7,4)))
side(V,24,456,dict(head='Cờ vua · Hiệp 2',tint=(56,48,38),glow=(230,200,150),fig=king(1),name='Bạch Vương',col=(255,246,220),side='Quân trắng',move='Hậu h5',cap=[],on=True))
side(V,1464,1896,dict(head='Tây Vực Tranh Hùng',tint=(14,14,20),glow=(120,130,160),fig=king(0),name='Hắc Vương',col=(196,204,222),side='Quân đen',move='Tốt e5',cap=[],on=False))
o={'co-tuong-doc':xq('co-tuong',0,1,0),'co-up-doc':xq('co-up',1,2,0),'co-vua-doc':cv(0),'co-tuong-ngang':A,'co-up-ngang':U,'co-vua-ngang':V}
for k,im in o.items(): im.resize((im.width//Z,im.height//Z),Image.LANCZOS).save(HERE/f'anh/{k}.png')
