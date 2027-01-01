"""Ảnh bìa (Thumbnail Generator): cận cảnh thế cờ quyết định, chữ lớn bên cạnh. Ngang 1280x720, dọc 1080x1920. Chỉ vẽ thế đã xảy ra trong ván, chữ không nêu điều sai."""
import copy

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import cau_hinh, chien_thuat, hud, quan_ve, ve
from .ban_ve import BoCuc, nen_ban

MAU = {"ngang": {"w": 1920, "h": 1080, "rong": 1330, "tam": (1290, 545), "chu": (64, 860)}, "doc": {"w": 1080, "h": 1920, "rong": 1008, "tam": (540, 1300), "chu": (60, 1020)}}


def ve_bia(van, i, dons, chu, phu, tep, ngang=True):
    """i: nước quyết định. Bàn vẽ ở thế sau nước đó, kèm vệt đi và dấu đòn. i = 0: thế chưa có nước nào, chỉ vẽ bàn."""
    m = MAU["ngang" if ngang else "doc"]; bc = copy.copy(BoCuc(van.mon, "ngang" if ngang else "doc")); n = van.nuoc[i - 1] if i else None; vua = van.o_tuong(0, van.toi_luot(0)); den, tu = (n.den, n.tu) if n else (vua, vua); bc.bw = m["rong"]; bc.u = bc.bw / bc.cot; bc.bh = int(bc.u * bc.hang); g = ((den[0] * 2 + tu[0]) / 3, (den[1] * 2 + tu[1]) / 3); bc.x, bc.y = int(m["tam"][0] - (g[0] + .5) * bc.u), int(m["tam"][1] - bc.bh + (g[1] + .5) * bc.u)
    if ngang: bc.x = int(np.clip(bc.x, 1920 - bc.bw - 40, 640)); bc.y = int(np.clip(bc.y, 1080 - bc.bh - 30, 30))
    else: bc.x, bc.y = (1080 - bc.bw) // 2, 1920 - bc.bh - 44          # khổ dọc: bàn trọn vẹn ở dưới, chữ ở trên, không đè lên quân nào
    img = _nen(bc); n and chien_thuat.nuoc_vua_di(img, bc, tu, den, 1, .5); k = {"t0": 0, "t1": 9}; ve.loe(img, *bc.tam(den), bc.u * 1.5, (255, 210, 110), .8, 1.5)
    for d in dons:
        if d["don"] in ("chieu", "chieu-het"): chien_thuat.ve_dau(img, bc, {"loai": "vong", "kieu": "chieu", "o": d["o"][:1], **k}, 1, "duoi")
        if d["don"] == "don-doi": [chien_thuat.ve_dau(img, bc, {"loai": "mui-ten", "kieu": "tan-cong", "tu": n.den, "den": o, **k}, 1, "duoi") for o in d["o"][:3]]
    for o, q in sorted(van.the[i].items(), key=lambda x: -x[0][1]): quan_ve.ve_quan(img, bc, q, *bc.tam(o), 1.16 if o == den else 1, .5 if o == den else 0)
    if any(d["don"] == "xuat-sac" for d in dons): chien_thuat.ve_dau(img, bc, {"loai": "huy-hieu", "kieu": "xuat-sac", "o": n.den, **k}, 1, "tren")
    im = Image.fromarray(img); w, h = im.size; yy, xx = np.mgrid[0:h, 0:w]; a = np.clip(1.24 - xx / (w * .52), 0, 1) ** .7 if ngang else np.clip((bc.y - 20 - yy) / 160, 0, 1) * .62; toi = Image.fromarray((a * 245).astype(np.uint8)); im.paste((12, 10, 16), (0, 0), toi); g = ImageDraw.Draw(im); x0, x1 = m["chu"]; dong = _xuong(g, chu, x1 - x0, 236 if ngang else 220, h if ngang else bc.y - 230)
    f, ds = dong; cao = int(f.size * 1.16); y = (h - cao * len(ds)) // 2 - 40 if ngang else 78 + (bc.y - 230 - cao * len(ds)) // 2; bong = Image.new("L", im.size); gb = ImageDraw.Draw(bong); neo, x = ("lm", x0) if ngang else ("mm", w // 2)
    for i_, s in enumerate(ds): gb.text((x + 5, y + cao * i_ + cao // 2 + 7), s, font=f, fill=255, anchor=neo, stroke_width=8)
    im.paste((0, 0, 0), (0, 0), bong.filter(ImageFilter.GaussianBlur(9))); g = ImageDraw.Draw(im)
    for i_, s in enumerate(ds): g.text((x, y + cao * i_ + cao // 2), s, font=f, fill=(255, 222, 128) if i_ % 2 == 0 else (255, 250, 238), anchor=neo, stroke_width=3, stroke_fill=(40, 20, 6))
    fp = hud.kh.fit(g, phu, hud.B, 27, (x1 - x0) // 2); yp = y + cao * len(ds) + 44; g.text((x, yp), phu, font=fp, fill=(255, 250, 238), anchor=neo, stroke_width=3, stroke_fill=(20, 12, 8)); im = im.resize((1280, 720), Image.LANCZOS) if ngang else im; im.save(tep, quality=92, optimize=True); return im


def _xuong(g, s, w, z, tran):
    """Chia chữ thành 1 tới 3 dòng, chọn cỡ lớn nhất vừa bề ngang và bề cao. Dấu | trong kịch bản là chỗ được phép xuống dòng, để không cắt giữa cụm nghĩa."""
    t = [c.strip() for c in s.split("|")] if "|" in s else s.split(); tot = None
    for n in range(1, min(3, len(t)) + 1):
        for cat in _cach(len(t), n):
            ds = [" ".join(t[a:b]) for a, b in zip([0, *cat], [*cat, len(t)])]; k = z
            while max(g.textlength(d, font=hud.TT(k / 2)) for d in ds) > w or k * 1.16 * n > tran: k -= 4
            if tot is None or k > tot[0] + 6: tot = (k, ds)
    return hud.TT(tot[0] / 2), tot[1]


def _cach(m, n):
    from itertools import combinations
    return combinations(range(1, m), n - 1)


def _nen(bc): return nen_ban(bc)
