"""Hiệu ứng võ lâm (Visual Effects): kiếm khí, vệt chém, sóng xung kích, bụi mực, tia sáng, lóe chiêu, kết trận. Vẽ bằng công thức, không dùng ảnh ngoài.

Hiệu ứng: {"ten", "o" hoặc "tu" và "den", "t0", "t1", "mau", "hat"}. lop 'duoi' nằm dưới quân, 'tren' nằm trên."""
import math
from functools import lru_cache

import cv2
import numpy as np

from . import don_danh, ve
from .chuyen_dong import kep, muot, ra

DUOI = {"song-xung-kich", "tia-sang", "kiem-khi", "loe-chieu"}
TEN = {"song-xung-kich": "Sóng xung kích", "tia-sang": "Tia sáng", "kiem-khi": "Kiếm khí", "loe-chieu": "Ánh sáng xuất chiêu", "vet-chem": "Vệt chém", "bui-muc": "Bụi mực", "cot-sang": "Cột sáng hóa quân", "ket-tran": "Kết trận", "nguoi-toi": "Tối dần quanh bàn"}


def ve_hieu_ung(img, bc, e, t, lop, manh=1.0):
    if e["ten"][:4] == "don-": return don_danh.ve_don(img, bc, e, t, lop, manh)
    if not e["t0"] <= t < e["t1"] or (lop == "duoi") != (e["ten"] in DUOI): return
    p = (t - e["t0"]) / (e["t1"] - e["t0"]); u = bc.u; mau = tuple(e.get("mau", (255, 214, 130))); x, y = bc.tam(e["o"]) if "o" in e else (0, 0); H[e["ten"]](img, bc, e, p, u, mau, x, y, manh)


def _song(img, bc, e, p, u, mau, x, y, m):
    for k, tre in enumerate((0, .22)):
        q = kep((p - tre) / (1 - tre))
        if 0 < q < 1:
            r = u * (.45 + 1.75 * ra(q)); a = (1 - q) ** 1.4 * m * (.85 if k == 0 else .5)
            ve.nen_net(img, (x - r - 12, y - r - 12, x + r + 12, y + r + 12), lambda c, ox, oy: (ve.vong(c, (x - ox, y - oy), r, mau, u * .13 * (1 - q) + 1), ve.vong(c, (x - ox, y - oy), r * .93, (255, 255, 255), u * .04 * (1 - q) + 1)), a)


@lru_cache(8)
def _tia(d, hat):
    r = np.random.default_rng(hat); yy, xx = (np.mgrid[0:d, 0:d] + .5) / d * 2 - 1; g, b = np.arctan2(yy, xx), np.hypot(xx, yy); s = np.zeros((d, d))
    for i in range(13): s += np.clip(1 - np.abs(np.angle(np.exp(1j * (g - i * 2 * np.pi / 13 - r.uniform(-.12, .12))))) / r.uniform(.05, .13), 0, 1) * r.uniform(.5, 1)
    return (s * np.clip(1 - b, 0, 1) ** 1.3 * np.clip(b * 5, 0, 1)).astype(np.float32)


def _tia_sang(img, bc, e, p, u, mau, x, y, m):
    d = int(u * 3.6); g = cv2.warpAffine(_tia(d, e.get("hat", 1) % 5), cv2.getRotationMatrix2D((d / 2, d / 2), 26 * p, .55 + .55 * ra(p)), (d, d)); a = math.sin(math.pi * p ** .6); ve.cong_mat_na(img, int(x - d / 2), int(y - d / 2), g, mau, .85 * a * m); ve.loe(img, x, y, u * 1.25, mau, .55 * a * m)


def _loe(img, bc, e, p, u, mau, x, y, m): ve.loe(img, x, y, u * (.9 + .6 * ra(p)), mau, .9 * (1 - p) ** 1.5 * m, 1.6)


def _kiem_khi(img, bc, e, p, u, mau, x, y, m):
    """Vệt sáng thon theo đường đi, đầu theo sát quân, đuôi tan dần."""
    a, b = bc.tam(e["tu"]), bc.tam(e["den"]); L = math.dist(a, b); dau, duoi = muot(kep(p / .55)), muot(kep((p - .30) / .70))
    if L < 2 or dau <= duoi: return
    at = lambda k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); h, d = at(dau), at(duoi); g = at(duoi + (dau - duoi) * .82); hop = (min(a[0], b[0]) - u, min(a[1], b[1]) - u, max(a[0], b[0]) + u, max(a[1], b[1]) + u)
    for mm, w, al in ((mau, .30, .40), (mau, .17, .65), ((255, 255, 250), .07, .9)):
        ve.nen_net(img, hop, lambda c, ox, oy: ve.da_giac(c, [(d[0] - ox, d[1] - oy), (g[0] + n[0] * u * w - ox, g[1] + n[1] * u * w - oy), (h[0] - ox, h[1] - oy), (g[0] - n[0] * u * w - ox, g[1] - n[1] * u * w - oy)], mm), al * m * (1 - p) ** .5)


def _chem(img, bc, e, p, u, mau, x, y, m):
    """Một đường gươm cong lướt qua quân bị ăn."""
    g = math.radians(e.get("huong", -38)); co, si = math.cos(g), math.sin(g); k0, k1 = kep(p * 1.9 - .75), kep(p * 1.9); pts = []
    for i in range(15):
        k = k0 + (k1 - k0) * i / 14; a = (k - .5) * 2; px, py = a * u * .95, -u * .20 * (1 - a * a); pts.append((x + px * co - py * si, y + px * si + py * co, math.sin(math.pi * i / 14)))
    if k1 - k0 < .02: return
    hop = (x - u * 1.3, y - u * 1.3, x + u * 1.3, y + u * 1.3)
    for mm, w, al in ((mau, .15, .55), ((255, 255, 255), .06, .95)):
        tren = [(q[0] + si * u * w * q[2], q[1] - co * u * w * q[2]) for q in pts]; duoi = [(q[0] - si * u * w * q[2], q[1] + co * u * w * q[2]) for q in pts]; ve.nen_net(img, hop, lambda c, ox, oy: ve.da_giac(c, [(a - ox, b - oy) for a, b in tren + duoi[::-1]], mm), al * m * (1 - p ** 3))


def _muc(img, bc, e, p, u, mau, x, y, m):
    """Bụi mực bắn ra rồi tan. Hạt giống cố định nên lần nào cũng vẽ y hệt."""
    r = np.random.default_rng(e.get("hat", 1)); n = 26; g = r.uniform(0, 2 * np.pi, n) if "huong" not in e else np.radians(e["huong"]) + r.normal(0, .75, n); v = r.gamma(2.2, .34, n); cu = r.uniform(.035, .12, n) * u; q = ra(p); al = (1 - p) ** 1.2 * m
    def ham(c, ox, oy):
        for i in range(n): d = u * (.35 + 1.05 * v[i] * q); ve.vong(c, (x + math.cos(g[i]) * d - ox, y + math.sin(g[i]) * d + u * .22 * p * p - oy), max(.8, cu[i] * (1 - .6 * p)), (22, 20, 24) if i % 4 else mau, 0)
    ve.nen_net(img, (x - u * 2.6, y - u * 2.6, x + u * 2.6, y + u * 2.6), ham, al * .85)


def _cot(img, bc, e, p, u, mau, x, y, m):
    h, w = int(u * 2.6), int(u * 1.1); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); g = np.clip(1 - np.abs(xx / w - .5) * 2, 0, 1) ** 2 * np.clip(yy / h, 0, 1) ** .7; ve.cong_mat_na(img, int(x - w / 2), int(y + u * .45 - h), g, mau, .9 * math.sin(math.pi * p) * m)


def _ket(img, bc, e, p, u, mau, x, y, m):
    """Kết trận: bàn tối lại quanh Tướng, tàn vàng bay lên."""
    toi(img, bc, (x, y), .46 * muot(kep(p / .25)) * muot(kep((1 - p) / .12)), 2.0); r = np.random.default_rng(e.get("hat", 3)); n = 34; px, pha, v, c0 = r.uniform(bc.x, bc.x + bc.bw, n), r.random(n), r.uniform(.5, 1.1, n), r.uniform(1.3, 3.4, n)
    for i in range(n):
        k = (p * 2.2 * v[i] + pha[i]) % 1; yy = bc.y + bc.bh * (1.02 - k); ve.loe(img, px[i] + 14 * math.sin(6 * k + i), yy, c0[i] * 4.5, mau, .85 * math.sin(math.pi * k) * muot(kep(p * 4)) * muot(kep((1 - p) * 5)) * m, 1.2)


def toi(img, bc, tam, al, ban_kinh=2.4):
    """Tối dần ra xa tâm, chỉ trong lòng bàn."""
    if al <= .01: return
    s = 8; w, h = bc.bw // s, bc.bh // s; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot(bc.x + xx * s - tam[0], bc.y + yy * s - tam[1]) / bc.u; g = 1 - al * np.clip((d - ban_kinh * .5) / ban_kinh, 0, 1); g = cv2.resize(g, (bc.bw, bc.bh), interpolation=cv2.INTER_LINEAR); r = img[bc.y:bc.y + bc.bh, bc.x:bc.x + bc.bw]; g8 = (g * 255).astype(np.uint8); cv2.multiply(r, cv2.merge([g8] * 3), dst=r, scale=1 / 255)


def _nguoi(img, bc, e, p, u, mau, x, y, m): toi(img, bc, (x, y), .34 * muot(kep(p * 5)) * muot(kep((1 - p) * 5)))


H = {"song-xung-kich": _song, "tia-sang": _tia_sang, "loe-chieu": _loe, "kiem-khi": _kiem_khi, "vet-chem": _chem, "bui-muc": _muc, "cot-sang": _cot, "ket-tran": _ket, "nguoi-toi": _nguoi}
