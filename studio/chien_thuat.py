"""Vẽ dấu chiến thuật lên bàn (Tactical Visualization). Mọi dấu nằm dưới quân cờ nên không che mặt quân; huy hiệu nằm ở góc ô.

Dấu: {"loai", "kieu", "o" hoặc "tu" và "den", "t0", "t1"}. Dấu hiện dần trong 0,25 giây đầu, tắt dần trong 0,25 giây cuối, hết giờ là hết hẳn."""
import math

import cv2
import numpy as np

from . import cau_hinh, ve
from .chuyen_dong import kep, muot

MAU = {k: tuple(v) for k, v in cau_hinh("giao-dien")["dau"].items()}
LOAI = {"mui-ten": "Mũi tên", "duong": "Đường đe dọa hoặc đường chiếu", "vong": "Vòng mục tiêu", "o": "Tô ô", "nguy": "Vùng nguy hiểm", "ghim": "Quân bị ghim", "huy-hieu": "Huy hiệu nước đi", "so": "Số thứ tự đòn phối hợp"}


def do_dam(d, t): return muot(kep((t - d["t0"]) / .25)) * muot(kep((d["t1"] - t) / .25))


def ve_dau(img, bc, d, t, lop):
    """lop: 'duoi' vẽ trước quân, 'tren' vẽ sau quân."""
    if not d["t0"] <= t <= d["t1"] or (lop == "tren") != (d["loai"] in ("huy-hieu", "so")): return
    al = do_dam(d, t); mau = MAU[d["kieu"]]; u = bc.u; tuoi = t - d["t0"]
    if d["loai"] == "mui-ten": mui_ten(img, bc.tam(d["tu"]), bc.tam(d["den"]), u, mau, muot(kep(tuoi / .38)), al, d["kieu"] in ("bien", "phong-thu"))
    elif d["loai"] == "duong": duong(img, [bc.tam(o) for o in d["o"]], u, mau, muot(kep(tuoi / .30)), al, tuoi)
    elif d["loai"] == "vong":
        for o in d["o"]: vong(img, bc.tam(o), u, mau, al, tuoi)
    elif d["loai"] == "nguy":
        for o in d["o"]: nguy(img, bc, o, mau, al, tuoi)
    elif d["loai"] == "o":
        for o in d["o"]: to_o(img, bc, o, mau, al * .55)
    elif d["loai"] == "ghim": duong(img, [bc.tam(o) for o in d["o"]], u, mau, muot(kep(tuoi / .30)), al, 0); vong(img, bc.tam(d["o"][1]), u, mau, al, tuoi)
    elif d["loai"] == "huy-hieu": huy_hieu(img, bc, d["o"], d["kieu"], mau, al, tuoi)
    elif d["loai"] == "so":
        for i, o in enumerate(d["o"]): so(img, bc, o, i + 1, mau, al * kep((tuoi - .18 * i) / .2))


def _dich(p, q, r): d = math.dist(p, q) or 1; return p[0] + (q[0] - p[0]) * r / d, p[1] + (q[1] - p[1]) * r / d


def mui_ten(img, p, q, u, mau, k, al, dut=False):
    """Mũi tên mọc từ quân này tới quân kia, dừng trước mép quân đích."""
    L = math.dist(p, q)
    if L < 2 or k <= 0: return
    a, b = _dich(p, q, u * .30), _dich(q, p, u * .40); L = math.dist(a, b); e = _dich(a, b, max(L * k, u * .1)); day = u * .115; dau = u * .30; g = _dich(e, a, min(dau, math.dist(a, e) * .9)); n = ((e[1] - g[1]) / max(math.dist(e, g), 1e-3), -(e[0] - g[0]) / max(math.dist(e, g), 1e-3))
    hop = (min(p[0], q[0]) - u, min(p[1], q[1]) - u, max(p[0], q[0]) + u, max(p[1], q[1]) + u)
    def ham(c, ox, oy):
        o = lambda r: (r[0] - ox, r[1] - oy); ca = lambda w: [o((e[0], e[1])), o((g[0] + n[0] * w, g[1] + n[1] * w)), o((g[0] - n[0] * w, g[1] - n[1] * w))]
        for m, them in (((22, 20, 18), u * .05), (mau, 0)):
            if dut:
                m1, d = 0.0, math.dist(a, g)
                while m1 < d: ve.net(c, o(_dich(a, g, m1)), o(_dich(a, g, min(m1 + u * .16, d))), m, day * .8 + them); m1 += u * .27
            else: ve.net(c, o(a), o(g), m, day + them)
            ve.da_giac(c, ca(dau * .62 + them * .8), m)
    ve.nen_net(img, hop, ham, al * .95)


def duong(img, ps, u, mau, k, al, tuoi):
    """Đường nhắm: nét đứt chạy dọc theo hướng tấn công."""
    p, q = ps[0], ps[-1]; hop = (min(p[0], q[0]) - u, min(p[1], q[1]) - u, max(p[0], q[0]) + u, max(p[1], q[1]) + u); L = math.dist(p, q) * k
    def ham(c, ox, oy):
        s = (tuoi * u * 1.4) % (u * .34) - u * .34
        while s < L:
            a, b = max(s, u * .3), min(s + u * .20, L)
            if b > a: x, y = _dich(p, q, a), _dich(p, q, b); [ve.net(c, (x[0] - ox, x[1] - oy), (y[0] - ox, y[1] - oy), m, w) for m, w in (((20, 14, 14), u * .115), (mau, u * .07))]
            s += u * .34
    ve.nen_net(img, hop, ham, al * .92); ve.loe(img, *q, u * .85, mau, .34 * al * k)


def vong(img, o, u, mau, al, tuoi):
    r = u * (.545 + .035 * math.sin(tuoi * 5.2) + .30 * (1 - muot(kep(tuoi / .28))))
    def ham(c, ox, oy): ve.vong(c, (o[0] - ox, o[1] - oy + 2), r, (18, 18, 18), u * .11); ve.vong(c, (o[0] - ox, o[1] - oy + 2), r, mau, u * .065)
    ve.loe(img, *o, u * .95, mau, .36 * al); ve.nen_net(img, (o[0] - u, o[1] - u, o[0] + u, o[1] + u), ham, al)


def _khung_o(bc, o): x, y = bc.tam(o); m = bc.u / 2 - (0 if bc.mon == "co-vua" else 3); return x - m, y - m, x + m, y + m


def to_o(img, bc, o, mau, al):
    x0, y0, x1, y1 = _khung_o(bc, o); ve.nen_net(img, (x0, y0, x1 - 1, y1 - 1), lambda c, ox, oy: c.__setitem__(slice(None), mau), al)


def nguy(img, bc, o, mau, al, tuoi):
    """Vùng nguy hiểm: gạch chéo đỏ, đậm nhạt theo nhịp."""
    x0, y0, x1, y1 = _khung_o(bc, o); b = bc.u * .20
    def ham(c, ox, oy):
        k = -bc.u
        while k < bc.u * 1.1: ve.net(c, (x0 - ox + k, y1 - oy), (x0 - ox + k + bc.u, y0 - oy), mau, b * .42); k += b
        cv2.rectangle(c, (1, 1), (c.shape[1] - 2, c.shape[0] - 2), mau, max(2, int(bc.u * .035)), cv2.LINE_AA)
    ve.nen_net(img, (x0, y0, x1 - 1, y1 - 1), ham, al * (.50 + .12 * math.sin(tuoi * 5)))


def _goc(bc, o): x, y = bc.tam(o); d = bc.u * (.36 if bc.mon == "co-vua" else .40); return min(x + d, bc.x + bc.bw - bc.u * .10), max(y - d, bc.y + bc.u * .08)


def huy_hieu(img, bc, o, kieu, mau, al, tuoi):
    """Ngôi sao vàng cho nước xuất sắc, dấu chéo đỏ cho sai lầm. Đặt ở góc ô, ngoài mặt chữ."""
    x, y = _goc(bc, o); k = kep(tuoi / .22); r = bc.u * .20 * (1 + .5 * math.sin(math.pi * k) * (k < 1)) * muot(kep(k * 1.6))
    if r < 2: return
    def ham(c, ox, oy):
        p = (x - ox, y - oy); ve.vong(c, p, r * 1.16, (24, 22, 22), 0); ve.vong(c, p, r, mau, 0)
        if kieu == "xuat-sac": ve.da_giac(c, [(p[0] + r * (.70 if i % 2 == 0 else .30) * math.sin(math.pi * i / 5), p[1] - r * (.70 if i % 2 == 0 else .30) * math.cos(math.pi * i / 5)) for i in range(10)], (60, 38, 8))
        else: [ve.net(c, (p[0] - r * .42 * g, p[1] - r * .42), (p[0] + r * .42 * g, p[1] + r * .42), (255, 244, 238), r * .26) for g in (1, -1)]
    ve.nen_net(img, (x - r * 2, y - r * 2, x + r * 2, y + r * 2), ham, al)


def so(img, bc, o, n, mau, al):
    x, y = _goc(bc, o); r = bc.u * .17
    def ham(c, ox, oy):
        p = (x - ox, y - oy); ve.vong(c, p, r * 1.18, (24, 22, 22), 0); ve.vong(c, p, r, mau, 0); f = r / 22; (w, h), _ = cv2.getTextSize(str(n), cv2.FONT_HERSHEY_DUPLEX, f, 2); cv2.putText(c, str(n), (int(p[0] - w / 2), int(p[1] + h / 2)), cv2.FONT_HERSHEY_DUPLEX, f, (40, 26, 6), 2, cv2.LINE_AA)
    ve.nen_net(img, (x - r * 2, y - r * 2, x + r * 2, y + r * 2), ham, al)


def nuoc_vua_di(img, bc, a, b, al, t, vet=True):
    """Dấu nước vừa đi theo ảnh mẫu: cờ vua tô hai ô, cờ tướng và cờ úp có vệt đứt và quầng vàng quanh quân. vet=False: chỉ còn quầng, dùng trong biến giả định vì ở đó đã có mũi tên xanh."""
    if al <= .01: return
    if bc.mon == "co-vua":
        g = cau_hinh_o()
        for o in (a, b): to_o(img, bc, o, g["xanh"] if (o[0] + o[1]) % 2 == 0 else g["kem"], al)
        return
    mau = MAU["nuoc-vua-di"]; p, q = bc.tam(a), bc.tam(b); u = bc.u; hop = (min(p[0], q[0]) - u, min(p[1], q[1]) - u, max(p[0], q[0]) + u, max(p[1], q[1]) + u)
    def ham(c, ox, oy):
        L = math.dist(p, q) - u * .60; s = u * .12
        for m, w in (((30, 34, 30), 9), (mau, 5)):
            s = u * .12
            while vet and s < L - u * .12: x, y = _dich(p, q, s), _dich(p, q, min(s + u * .13, L - u * .10)); ve.net(c, (x[0] - ox, x[1] - oy), (y[0] - ox, y[1] - oy), m, w * u / 98); s += u * .22
        e, g = _dich(p, q, L), _dich(p, q, L - u * .22); d = math.dist(p, q); n = (-(q[1] - p[1]) / d * u * .15, (q[0] - p[0]) / d * u * .15)
        if vet and L > u * .3: ve.da_giac(c, [(e[0] - ox, e[1] - oy), (g[0] + n[0] - ox, g[1] + n[1] - oy), (g[0] - n[0] - ox, g[1] - n[1] - oy)], mau)
        ve.vong(c, (p[0] - ox, p[1] - oy), u * .10, (30, 34, 30), 0); ve.vong(c, (p[0] - ox, p[1] - oy), u * .08, mau, 0); ve.vong(c, (q[0] - ox, q[1] - oy + 1), u * .505, mau, 0)
    ve.loe(img, *q, u * .80, mau, (.50 + .10 * math.sin(t * 3.1)) * al, 1.4); ve.nen_net(img, hop, ham, al)


def cau_hinh_o(): return _O
_O = {k: tuple(v) for k, v in cau_hinh("giao-dien")["o_vua_di"].items()}
