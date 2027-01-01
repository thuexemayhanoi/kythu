"""Vẽ bàn cờ (Board Renderer): dùng nguyên mã bàn mẫu trong ban-co/, thêm bố cục theo khổ và đổi ô cờ ra tọa độ điểm ảnh."""
import hashlib

import ban
import numpy as np
from PIL import Image

from . import CACHE, GOC, cau_hinh, ve

KHO = cau_hinh("kho")


class BoCuc:
    """Hình học của một video: khổ, bàn, tâm từng ô. Mọi thứ vẽ lên bàn đều hỏi tâm ô ở đây nên không lệch nhau."""

    def __init__(s, mon, kho):
        k = KHO[kho]; b = k[mon]; s.mon, s.kho, s.w, s.h, s.k = mon, kho, k["w"], k["h"], k; s.ngang = s.w > s.h; s.cot, s.hang = (8, 8) if mon == "co-vua" else (9, 10)
        s.x, s.y, s.bw = b["x"], b["y"], b["rong"]; s.u = s.bw / s.cot; s.bh = int(s.u * s.hang); s.an_toan = k["an_toan"]; s.vien = 24

    def tam(s, o): return s.x + (o[0] + .5) * s.u, s.y + s.bh - (o[1] + .5) * s.u - (0 if s.mon == "co-vua" else 3)
    def hop(s, them=0): m = s.vien + them; return max(0, s.x - m), max(0, s.y - m), min(s.w, s.x + s.bw + m), min(s.h, s.y + s.bh + m)


def nen_ban(bc):
    """Phông, khung và bàn trống, chưa có quân. Có cache trên đĩa vì mỗi lần vẽ mất vài giây."""
    ma = hashlib.sha256((GOC / "ban-co/ban.py").read_bytes() + f"{bc.mon}{bc.kho}{bc.x},{bc.y},{bc.bw},{bc.k[bc.mon].get('lech_nen', 0)}".encode()).hexdigest()[:12]; tep = CACHE / "hinh" / f"ban-{bc.mon}-{bc.kho}-{ma}.png"
    if not tep.exists():
        ban.LECH = bc.k[bc.mon].get("lech_nen", 0)
        im = ban.cv(bc.ngang, bc.bw, (bc.x, bc.y), {}) if bc.mon == "co-vua" else ban.xq(bc.mon, bc.mon == "co-up", 2 if bc.mon == "co-up" else 1, bc.ngang, bc.bw, (bc.x, bc.y), {})
        ban.LECH = 0; tep.parent.mkdir(parents=True, exist_ok=True); tam = tep.with_suffix(f".{id(im)}.png"); Image.fromarray(ve.giam(im)).save(tam); tam.replace(tep)
    return np.asarray(Image.open(tep).convert("RGB")).copy()
