"""Intro 10 giây cho từng môn: cờ tướng, cờ úp, cờ vua, khổ ngang và khổ dọc.

  python3 -m studio intro                       dựng cả sáu bản vào ra/intro
  python3 -m studio intro --mon co-up --kho doc
  python3 -m studio intro --gan <video.mp4> --srt <phu-de.srt> --mon co-up --ra <tệp mới>    gắn vào đầu một video, phụ đề lùi 10 giây

Theo chuẩn intro hai kênh cũ của chủ kênh: chỉ nhạc và tiếng động, không giọng đọc, không phụ đề, 10 giây, 150 nhịp một phút.
Hình dùng đúng bàn, quân, phông đã chốt của kênh; máy quay bay trên bàn cờ bằng phép chiếu phối cảnh thật. Nhạc và tiếng tổng hợp bằng mã, không mượn của ai.

  0,0  trăng lên sau núi: quân Tướng (cờ úp là quân úp, cờ vua là Vua)
  1,6  bốn chiến tướng lần lượt giáng xuống, mỗi quân một đòn một tiếng (cờ úp: quân úp, rồi lật ra Xe, Mã, Pháo)
  4,8  hai đạo quân lao vào nhau, chạm trận ở 6,4
  7,2  hai Tướng đối mặt, nín thở, lao vào nhau ở 8,33
  8,5  bàn cờ hiện ra, quân rơi vào chỗ, tên kênh đóng xuống"""
import math
import multiprocessing as mp
import os
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import ban
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import CACHE, GOC, am_thanh, cau_hinh, don_danh, hud, quan_ve, tieng_tran as T, ve
from .ban_ve import BoCuc
from .don_danh import kep, khoi, loe, muot, nhat, ra, sang, tia_lua

GIAY, FPS, TEN_KENH = 10, 30, cau_hinh("kenh")["ten"]; TEN_MON = {"co-tuong": "CỜ TƯỚNG", "co-up": "CỜ ÚP", "co-vua": "CỜ VUA"}; KHO = {"ngang": (1920, 1080), "doc": (1080, 1920)}
MOC = {"tuong": [1.6, 2.4, 3.2, 4.0], "giang": .20, "xung": 4.8, "cham": [6.40, 6.55, 6.70, 6.85, 7.00], "doi_mat": 7.2, "chem": 8.33, "ban": 8.5, "ten": 8.72, "mon": 9.20}
VAO = {"co-tuong": [("N", 0, "Mã"), ("R", 1, "Xe"), ("C", 0, "Pháo"), ("B", 1, "Tượng")], "co-up": [("X", 1, "Quân úp"), ("R", 0, "Xe"), ("N", 1, "Mã"), ("C", 0, "Pháo")], "co-vua": [("N", 0, "Mã"), ("R", 1, "Xe"), ("B", 0, "Tượng"), ("Q", 1, "Hậu")]}
VANG = (255, 214, 120); MAU = {"co-tuong": ((120, 26, 20), (16, 42, 74)), "co-up": ((112, 20, 24), (26, 20, 40)), "co-vua": ((120, 78, 40), (28, 28, 46))}


# ---------------------------------------------------------------- máy quay phối cảnh
class May:
    """Máy quay thật: đặt ở C, nhìn vào L, tiêu cự F. Đơn vị là ô cờ, gốc ở giữa bàn, trục y chạy về phía quân đen, z lên trời."""
    def __init__(s, C, L, F, w, h, nghieng=0.0):
        s.C = np.float64(C); f = np.float64(L) - s.C; s.f = f / np.linalg.norm(f); r = np.cross(s.f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, s.f); c, q = math.cos(nghieng), math.sin(nghieng); s.r, s.u = c * r + q * u, -q * r + c * u; s.F, s.w, s.h = F, w, h; s.K = np.stack([F * s.r + w / 2 * s.f, -F * s.u + h / 2 * s.f, s.f])
    def sau(s, p): return float((np.float64(p) - s.C) @ s.f)
    def chieu(s, p): x = s.K @ (np.float64(p) - s.C); return x[0] / x[2], x[1] / x[2]
    def phang(s, z): return s.K @ np.array([[1, 0, -s.C[0]], [0, 1, -s.C[1]], [0, 0, z - s.C[2]]])          # mặt phẳng cao z ra màn hình


def _dan4(img, spr, goc, al=1.0):
    """Dán ảnh RGBA (nhân sẵn) vào tứ giác bốn đỉnh trên màn hình."""
    q = np.float32(goc); x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 1; x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, img.shape[1]), min(y1, img.shape[0])
    if x1c - x0c < 2 or y1c - y0c < 2 or x1 - x0 > 6000: return
    h, w = spr.shape[:2]; k = max(1, int(min(w / max(8, x1 - x0), h / max(8, y1 - y0)))); spr = cv2.resize(spr, (w // k, h // k), interpolation=cv2.INTER_AREA) if k > 1 else spr; h, w = spr.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(q - np.float32((x0c, y0c)))); ve.tron(img[y0c:y1c, x0c:x1c], cv2.warpPerspective(spr, M, (x1c - x0c, y1c - y0c), flags=cv2.INTER_LINEAR), al)


@lru_cache(4)
def _mat_ban(mon):
    """Bàn cờ nét gấp đôi, cắt cả khung: (ảnh, số điểm ảnh một ô, lệch tâm)."""
    bc = BoCuc(mon, "doc-day"); f = CACHE / "hinh" / f"intro-ban-{mon}.png"
    if not f.exists(): f.parent.mkdir(parents=True, exist_ok=True); im = ban.cv(False, bc.bw, (bc.x, bc.y), {}) if mon == "co-vua" else ban.xq(mon, mon == "co-up", 2 if mon == "co-up" else 1, False, bc.bw, (bc.x, bc.y), {}); im.crop(tuple(2 * v for v in bc.hop(0))).save(f.with_suffix(f".{os.getpid()}.png")); f.with_suffix(f".{os.getpid()}.png").replace(f)
    a, b, c, d = bc.hop(0); return np.asarray(Image.open(f).convert("RGB")), 2 * bc.u, ((bc.x + bc.bw / 2 - a) * 2, (bc.y + bc.bh / 2 - b) * 2)


@lru_cache(8)
def _nen(mon, w, h):
    """Phông ngang không có trăng (trăng của intro là quân Tướng), cắt vừa khổ, giữ đúng tỉ lệ."""
    a = Image.open(GOC / f"ban-co/nen/{mon}_ngang.png").convert("RGB"); k = max(w / a.width, h / a.height); W, H = round(a.width * k), round(a.height * k); x = (W - w) // 2; return np.asarray(a.resize((W, H), Image.LANCZOS).crop((x, (H - h) // 2, x + w, (H - h) // 2 + h)))


@lru_cache(64)
def _vien(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((x / w - .5) * 1.05, (y / h - .5) * 1.05); return cv2.merge([(255 * np.clip(1.14 - .95 * d ** 1.7 * 1.9, .30, 1)).astype(np.uint8)] * 3)


def _phong(mon, w, h, dx=0.0, chan_troi=None, phong=1.12, toi=1.0):
    """Phông trăng núi, trượt theo hướng máy quay để có thị sai."""
    a = _nen(mon, w, h); goc = (.44 if w > h else .40) * h; M = np.float32([[phong, 0, w / 2 * (1 - phong) + dx], [0, phong, (chan_troi if chan_troi is not None else goc) - goc * phong]]); r = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); return cv2.convertScaleAbs(r, alpha=toi) if toi != 1 else r


DAY = .20          # bề dày quân gỗ, tính bằng ô
@lru_cache(128)
def _mat_quan(mon, ma, ben): return quan_ve.mat(mon, ma, ben, 1120)
@lru_cache(128)
def _hong(mon, ma, ben): a = _mat_quan(mon, ma, ben)[..., 3:].astype(np.float32) / 255; return np.dstack([a * (112, 74, 40), a * 255]).astype(np.uint8)


def _bong_dat(img, m, x, y, r, al):
    q = [m.chieu((x + sx * r, y + sy * r, .002)) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; _dan4(img, _dom(), q, al)


@lru_cache(1)
def _dom(): d = 96; g = ve.quang(d, 1.0); return np.dstack([np.zeros((d, d, 3), np.uint8), (np.clip(g * 1.7, 0, 1) * 255).astype(np.uint8)])


def _quan3d(img, m, mon, ma, ben, x, y, z=0.0, lat=1.0, al=1.0, to=1.0):
    """Một quân trên bàn phối cảnh. Cờ tướng: khối gỗ tròn có bề dày. Cờ vua: quân đứng, quay mặt về máy."""
    if m.sau((x, y, z)) < .8: return
    a = _mat_quan(mon, ma, ben); u = 224.0
    if mon == "co-vua":
        _bong_dat(img, m, x + .10, y - .06, .62 * to, .72 * al * (1 - .5 * kep(z))); R = np.array([m.r[0], m.r[1], 0]); R /= np.linalg.norm(R); w, h = .62 * to, 1.34 * to; P = np.array([x, y, z]); q = [m.chieu(P - R * w + (0, 0, h)), m.chieu(P + R * w + (0, 0, h)), m.chieu(P + R * w), m.chieu(P - R * w)]; return _dan4(img, a, q, al)
    _bong_dat(img, m, x + .08, y - .10, .66 * to, .80 * al * (1 - .5 * kep(z))); w = a.shape[0] / u / 2 * to; o = lambda zz: [m.chieu((x + sx * w * max(.06, lat), y + sy * w, zz)) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; hong = _hong(mon, ma, ben)
    for k in range(5): _dan4(img, hong, o(z + DAY * to * k / 5), al)
    _dan4(img, a, o(z + DAY * to), al)


def _ban3d(img, m, mon, sang_=1.0):
    a, u, (cx, cy) = _mat_ban(mon); H = m.phang(0) @ np.array([[1 / u, 0, -cx / u], [0, -1 / u, cy / u], [0, 0, 1]]); w, h = m.w, m.h; gan = np.array([[x, y, 1] for x, y in ((0, 0), (a.shape[1], 0), (a.shape[1], a.shape[0]), (0, a.shape[0]))], float) @ H.T
    b = cv2.warpPerspective(a, H, (w, h), flags=cv2.INTER_LINEAR); mn = np.full(a.shape[:2], 255, np.uint8); mk = cv2.warpPerspective(mn, H, (w, h), flags=cv2.INTER_LINEAR)
    # điểm nằm sau lưng máy cũng chiếu lên màn hình, phải bỏ đi
    yy, xx = np.mgrid[0:h:8, 0:w:8]; I = np.linalg.inv(H); s = I[2, 0] * xx + I[2, 1] * yy + I[2, 2]; tr = cv2.resize((s * np.sign((I @ np.array([*m.chieu((0, 0, 0)), 1]))[2]) > 0).astype(np.uint8) * 255, (w, h), interpolation=cv2.INTER_LINEAR); mk = cv2.min(mk, tr)
    bong = cv2.GaussianBlur(cv2.resize(mk, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 5); bong = cv2.resize(bong, (w, h)); k = 255 - (bong * .62).astype(np.uint8); cv2.multiply(img, cv2.merge([k] * 3), dst=img, scale=1 / 255)
    if sang_ != 1: b = cv2.convertScaleAbs(b, alpha=sang_)
    n = 255 - mk; cv2.add(cv2.multiply(img, cv2.merge([n] * 3), scale=1 / 255), cv2.multiply(b, cv2.merge([mk] * 3), scale=1 / 255), dst=img)


class Man:
    """Bố cục giả để mượn nguyên bộ đòn của don_danh cho cảnh intro: chỉ cần cỡ ô và vị trí trên màn hình."""
    def __init__(s, mon, u, diem): s.mon, s.u, s.d = mon, u, diem
    def tam(s, o): return s.d[o]


def _don(img, mon, ma, u, a, b, s, lop, mau, hat=3, truoc=.45): don_danh.ve_don(img, Man(mon, u, {0: a, 1: b}), {"ten": f"don-{ma}", "tu": 0, "den": 1, "o": 1, "t0": -truoc, "t1": don_danh.SAU, "cham": 0, "mau": mau, "hat": hat}, s, lop)


# ---------------------------------------------------------------- năm cảnh
@lru_cache(8)
def _nui(mon, w, h):
    """Mặt nạ phần núi (không phải trời), để trăng mọc lên từ sau dãy núi xa."""
    k = 4; a = cv2.GaussianBlur(cv2.resize(_nen(mon, w, h), (w // k, h // k), interpolation=cv2.INTER_AREA), (0, 0), 1).astype(np.float32).mean(-1); t0, t1, n = int(.06 * h / k), int(.44 * h / k), 4; d = np.abs(a[t0 + n:t1] - a[t0:t1 - n]); d = np.minimum(d, np.percentile(d.max(0), 30)); W = 5
    tong, lui = d[:, 0].copy(), []          # tìm một đường chân núi liền từ trái sang phải, mỗi cột lệch không quá 5 điểm
    for x in range(1, d.shape[1]): m = np.stack([np.r_[np.full(max(0, j), -1e9), tong[max(0, -j):len(tong) - max(0, j)], np.full(max(0, -j), -1e9)] - .25 * abs(j) for j in range(-W, W + 1)]); i = m.argmax(0); lui.append(i - W); tong = m.max(0) + d[:, x]
    y = int(tong.argmax()); duong = [y]
    for i in lui[::-1]: y = int(np.clip(y - i[y], 0, len(tong) - 1)); duong.append(y)
    cot = np.interp(np.arange(w), np.arange(len(duong)) * k + k / 2, np.array(duong[::-1], float) + t0 + n / 2) * k; return cv2.GaussianBlur((np.arange(h)[:, None] > cot[None]).astype(np.uint8) * 255, (0, 0), 1.2)


def canh_trang(mon, w, h, t):
    p = kep(t / 1.6); z = 1.0 + .10 * muot(p); im = _nen(mon, w, h).copy(); nui = _nui(mon, w, h); R = .172 * h if w > h else .27 * w; x, y = w * .5, h * ((.58 if w > h else .56) - (.300 if w > h else .255) * ra(p)); tr = im.copy()
    anh = (255, 226, 170) if mon != "co-tuong" else (236, 240, 255); loe(tr, x, y, R * 3.0, anh, .55 * p ** .5); loe(tr, x, y, R * 1.7, anh, .75 * p ** .5)
    if mon == "co-vua": cv2.circle(tr, (int(x), int(y)), int(R), (250, 214, 150), -1, cv2.LINE_AA); s = quan_ve.mat(mon, "K", 1, int(R * 1.5 * 10)); ve.dan(tr, s, x, y, 1.0)
    else: s = quan_ve.mat(mon, "K" if mon == "co-tuong" else "X", 0, int(R / .452 * 10)); ve.dan(tr, s, x, y, 1.0)
    k = cv2.merge([nui] * 3); im = cv2.add(cv2.multiply(tr, 255 - k, scale=1 / 255), cv2.multiply(im, k, scale=1 / 255))
    for i in range(7): khoi(im, w * ((i * .19 + .03 * t * (1 + i % 3)) % 1.2 - .1), h * ((.47 if w > h else .44) + .05 * (i % 3)), h * (.16 + .04 * (i % 2)), {"co-tuong": (150, 176, 206), "co-up": (150, 66, 66), "co-vua": (226, 168, 116)}[mon], .30, i + 2, .2 * t)
    r = np.random.default_rng(4)
    for i in range(26): q = (r.random() + t * r.uniform(.10, .28)) % 1; xx, yy, c = r.random() * w, h * (1.02 - q), r.uniform(1.5, 4); loe(im, xx + 16 * math.sin(5 * q + i), yy, c * 4, VANG, .75 * math.sin(math.pi * q) * kep(t / .5), 1.3)
    M = cv2.getRotationMatrix2D((w / 2, h * .45), 0, z); im = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return cv2.convertScaleAbs(im, alpha=.25 + .75 * muot(kep(t / .45)))


@lru_cache(8)
def _tia_gio(w, h, cx, cy, hat):
    y, x = np.mgrid[0:h:2, 0:w:2].astype(np.float32); g = np.arctan2(y - cy, x - cx); b = np.hypot(x - cx, y - cy) / max(w, h); n = np.random.default_rng(hat).random(360).astype(np.float32); n = np.where(n > .72, (n - .72) / .28, 0); v = n[np.clip(((g + np.pi) / (2 * np.pi) * 360).astype(int), 0, 359)]; return cv2.resize(cv2.GaussianBlur(v * np.clip(b * 2.4 - .42, 0, 1), (0, 0), 1.3), (w, h))


def canh_tuong(mon, w, h, t, k):
    """Một chiến tướng giáng xuống. Cờ úp: quân úp đáp xuống rồi lật ra."""
    ma, ben, ten = VAO[mon][k]; s = t - MOC["tuong"][k] - MOC["giang"]; ng = w > h; mau_nen = MAU[mon][ben]; im = cv2.addWeighted(cv2.GaussianBlur(_phong(mon, w, h, dx=(-60 if k % 2 else 60) * (s + .2), phong=1.5), (0, 0), 9), .42, np.full((h, w, 3), mau_nen, np.uint8), .58, 0)
    x, y = (w * (.34 if k % 2 == 0 else .66), h * .50) if ng else (w * .5, h * .40); R = (.335 * h if ng else .36 * w); im = np.clip(im + _tia_gio(w, h, int(x), int(y), k)[..., None] * (52 + 60 * math.exp(-max(s, 0) / .15)) * (s > -.1), 0, 255).astype(np.uint8); loe(im, x, y, R * 2.3, tuple(min(255, int(c * 2.2 + 40)) for c in mau_nen), .55)
    rung = 17 * math.exp(-max(s, 0) / .10) * (s > 0); dx, dy = rung * math.sin(95 * s), rung * math.cos(83 * s); u = R * .86; mau = (255, 176, 96) if ben == 0 else (150, 214, 255); tu = (x - (u * 2.2 if ng else u * 1.2) * (1 if k % 2 == 0 else -1), y + u * (.5 if ng else 1.9)); day = ma if ma != "X" else "X"; lat = mon == "co-up" and ma != "X"
    roi = kep(1 + s / .20); to = (1 + 1.7 * (1 - roi ** 2.2)) if s < 0 else 1 + .05 * kep(s / .6) - .07 * math.sin(math.pi * kep(s / .12)); al = kep(roi * 1.6); u10 = int((R / .452 if mon != "co-vua" else R * 1.95) * 10); q, sx = (ma, ben), 1.0
    if lat:          # quân úp đáp xuống, lật ngay lúc chạm
        g = kep((s + .02) / .26); sx = abs(math.cos(math.pi * muot(g))); q = (ma if g >= .5 else "X", ben)
    if s >= -.2: _don(im, mon, day, u, tu, (x, y), s, "duoi", mau, k + 3, .2)
    ve.dan(im, quan_ve.bong(mon, q[0], q[1], u10), x + dx + 10 + 60 * (to - 1), y + dy + 18 + 90 * max(0, to - 1), to, al * .8, max(.05, sx)); ve.dan(im, quan_ve.mat(mon, q[0], q[1], u10), x + dx, y + dy, to, al, max(.05, sx))
    if s >= -.05: _don(im, mon, day, u, tu, (x, y), s - (.10 if lat else 0), "tren", mau, k + 3, .2)
    if s < .30 and lat and s > .08: tia_lua(im, x, y, u * 1.1, s - .08, VANG, k + 9, 30, None, 1, 1.9, .55)
    a = muot(kep((s - .05) / .16))
    if a > 0: m = _chu(ten, int((236 if ng else 210) * min(1, 4.6 / len(ten)) ** .8), VANG if ben == 0 else (222, 236, 255)); p = (w * (.72 if k % 2 == 0 else .28), h * .53) if ng else (w * .5, h * .74); ve.dan(im, m, p[0], p[1] + 26 * (1 - a), (1.25 - .25 * a), a * (1 - kep((s - .54) / .06)))
    return im


@lru_cache(32)
def _chu(t, co, mau, font="TT", gian=0):
    """Chữ có viền tối và quầng, vẽ gấp đôi, nhân sẵn alpha."""
    F = getattr(hud, font)(co); g = ImageDraw.Draw(Image.new("L", (8, 8))); w = sum(g.textlength(c, font=F) + gian * 2 for c in t) if gian else g.textlength(t, font=F); W, H = int(w) + 200, int(co * 2 * 1.9) + 120; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b = Image.new("L", (W, H)); db = ImageDraw.Draw(b); x0 = 100
    def ve_chu(d, **k):
        if not gian: return d.text((W / 2, H / 2), t, font=F, anchor="mm", **k)
        x = x0
        for c in t: d.text((x + gian, H / 2), c, font=F, anchor="lm", **k); x += g.textlength(c, font=F) + gian * 2
    ve_chu(db, fill=255, stroke_width=max(4, co // 16)); im.putalpha(b.filter(ImageFilter.GaussianBlur(max(6, co // 11))).point(lambda v: int(v * .85))); d = ImageDraw.Draw(im); ve_chu(d, fill=(34, 18, 8, 255), stroke_width=max(3, co // 26), stroke_fill=(34, 18, 8, 255))
    chu = Image.new("L", (W, H)); ve_chu(ImageDraw.Draw(chu), fill=255); y = np.linspace(0, 1, H)[:, None, None]; m = np.float32(mau); s = np.clip(m * 1.14 + 18, 0, 255); tt = m * .74; doc = np.where(y < .5, s + (m - s) * (y * 2), m + (tt - m) * (y * 2 - 1)); im.paste(Image.fromarray(np.broadcast_to(doc, (H, W, 3)).astype(np.uint8)), (0, 0), chu); return ve.nhan_alpha(im)


def _doi_hinh(mon):
    """Đội hình ra trận: (mã, bên, cột, hàng) với gốc ở giữa bàn."""
    if mon == "co-vua": return [(m, b, c - 3.5, (-1 if b == 0 else 1) * (3.5 if i == 0 else 2.5)) for b in (0, 1) for i, hang in enumerate(("RNBQKBNR", "PPPPPPPP")) for c, m in enumerate(hang)]
    o = []
    for b in (0, 1): d = -1 if b == 0 else 1; o += [(m, b, c - 4, d * 4.5) for c, m in enumerate("RNBAKABNR")] + [("C", b, c - 4, d * 2.5) for c in (1, 7)] + [("P", b, c - 4, d * 1.5) for c in (0, 2, 4, 6, 8)]
    return o


def canh_xung(mon, w, h, t):
    """Hai đạo quân lao vào nhau. Tuyến đầu chạm trận đúng năm mốc, quân thua vỡ tại chỗ."""
    p = (t - MOC["xung"]) / 1.6; q = kep((t - 6.4) / .8); ng = w > h; e = muot(kep(p)); C = np.array([-4.6 + 4.2 * e, -8.6 + 2.5 * e, 1.55 + .75 * e]) + np.array([2.7, .5, .9]) * muot(q); L = np.array([.2 - .2 * e, 1.2 - .9 * e, .30]); F = (1.12 * h if ng else .80 * h); C = C * (1 if ng else 1.18); rung = 11 * sum(math.exp(-(t - c) / .07) for c in MOC["cham"] if t >= c); m = May(C, L, F, w, h, .035 * math.sin(2 * t)); vx, vy = m.chieu(m.C + np.array([m.f[0], m.f[1], 0]) * 50)
    im = _phong(mon, w, h, dx=-m.f[0] * w * .42, chan_troi=vy, phong=1.35, toi=.92); _ban3d(im, m, mon)
    lao = lambda k: kep(p) ** 2.3 * k; quan = []; tuyen = {}
    for i, (ma, b, x, y) in enumerate(_doi_hinh(mon)):
        d = 1 if b == 0 else -1; dau = ma == "P"; dich = .62 if dau else 1.75 if ma in "NRCBQ" else 99; y1 = -d * dich if dich < 90 else y + d * .8; tre = 0 if dau else .10; k = lao(1) if dau else kep((p - tre) / (1 - tre)) ** 2.0; yy = y + (y1 - y) * k; nhun = .26 * abs(math.sin(2 * np.pi * (2.6 * t + .37 * i))) * kep(p * 4) * (1 - q * .7) * (1 if abs(y1 - y) > 1 else .3); quan.append([ma, b, x, yy, nhun, i])
        if dau: tuyen.setdefault(round(x, 1), {})[b] = len(quan) - 1
    cot = sorted(tuyen, key=lambda c: abs(c - .1))[:5]; cot = [cot[i] for i in (1, 2, 0, 4, 3)]; vo = {}; loai = {"co-vua": "QNRBP", "co-tuong": "NRCBA", "co-up": "XRXCN"}[mon]
    for j, (c, tc) in enumerate(zip(cot, MOC["cham"])):
        thang = j % 2; a, b = tuyen[c][thang], tuyen[c][1 - thang]
        if t >= tc: vo[b] = (tc, j); quan[a][3] += (1 if thang == 0 else -1) * .60 * kep((t - tc) / .10)
        if mon == "co-up" and t >= tc - .06: quan[a][0] = ("R", "C", "N", "P", "R")[j] if t >= tc + .02 else "X"
    hien = lambda ma, t_=0: "X" if mon == "co-up" and ma not in "K" and t_ == 0 else ma; thay = {tuyen[c][j % 2] for j, c in enumerate(cot)}
    for i in sorted(range(len(quan)), key=lambda i: -m.sau((quan[i][2], quan[i][3], 0))):
        ma, b, x, y, z, _ = quan[i]
        if i in vo: continue
        _quan3d(im, m, mon, hien(ma, i in thay), b, x, y, z)
    for i, (tc, j) in vo.items():          # quân thua vỡ ra
        ma, b, x, y, z, _ = quan[i]; s = t - tc; g = m.chieu((x, y, .15)); u = m.F / m.sau((x, y, 0))
        if 0 < s < .42: don_danh.ve_vo(im, Man(mon, u, {}), type("Q", (), {"ma": hien(ma), "ben": b}), g[0], g[1], s / .42, (.3 if j % 2 else -.3, -.5 if b else .5), loai[j], 30 + 40 * j)
    for j, (c, tc) in enumerate(zip(cot, MOC["cham"])):
        s = t - tc; g = m.chieu((c, .1, .30)); u = m.F / m.sau((c, 0, 0)) * 1.15
        if -.05 < s < don_danh.SAU: a = m.chieu((c, -2.2 if j % 2 == 0 else 2.2, .3)); _don(im, mon, loai[j], u, a, g, s, "duoi", (255, 190, 110), j + 2, .05); _don(im, mon, loai[j], u, a, g, s, "tren", (255, 190, 110) if j % 2 == 0 else (170, 220, 255), j + 2, .05)
    for i in range(12):          # bụi chiến trường cuốn theo hai đạo quân
        x = (i * 1.7) % 9 - 4.5; y = (-1 if i % 2 else 1) * (4.6 - 3.0 * kep(p) ** 2); g = m.chieu((x, y, .1)); z = m.sau((x, y, 0))
        if z > 1: khoi(im, g[0], g[1], m.F / z * (.9 + .5 * kep(p)), (198, 180, 150), (.13 if mon == "co-vua" else .24) * kep(p * 2), i, .5 * t)
    if rung > .3: im = cv2.warpAffine(im, np.float32([[1.02, 0, -.01 * w + rung * math.sin(90 * t)], [0, 1.02, -.01 * h + rung * math.cos(77 * t)]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    return im


def canh_doi_mat(mon, w, h, t):
    """Hai Tướng đối mặt hai bên một vết rách sáng, nín thở, rồi lao vào nhau."""
    ng = w > h; s = t - MOC["doi_mat"]; n0, n1 = MAU[mon]; yy, xx = np.mgrid[0:h:2, 0:w:2].astype(np.float32); f = ((xx - w / 2) * 1.0 + (yy - h / 2) * .34) if ng else ((yy - h / 2) * 1.0 + (xx - w / 2) * .30); f = cv2.resize(f, (w, h)); ma_ = np.clip(f / 3 + .5, 0, 1)[..., None]; ne = cv2.GaussianBlur(_phong(mon, w, h, dx=30 * s, phong=1.7), (0, 0), 12).astype(np.float32) * .30; A, B_ = (np.float32(n0) * 1.05, np.float32(n1) * 1.15) if ng else (np.float32(n1) * 1.15, np.float32(n0) * 1.05); im = np.clip(ne + A * (1 - ma_) + B_ * ma_, 0, 255).astype(np.uint8)
    R = .285 * h if ng else .33 * w; vao, lao = 1 - (1 - kep(s / .30)) ** 3, kep((t - 8.02) / .31) ** 2.6; u10 = int((R / .452 if mon != "co-vua" else R * 1.95) * 10); rung = 2.2 * kep((s - .3) / .4) * (lao == 0); d = (1.05 - .75 * vao) - .02 * kep((s - .3) / .5)
    dd = .5 - (.5 - .215) * 1 if ng else 0; x0, x1 = (w * (-.25 + .50 * vao), w * (1.25 - .50 * vao)) if ng else (w * .5, w * .5); y0, y1 = (h * .5, h * .5) if ng else (h * (1.22 - .50 * vao), h * (-.22 + .50 * vao)); k = lao * (.82 if ng else .80); cx, cy = w / 2, h / 2; x0, x1, y0, y1 = x0 + (cx - x0) * k, x1 + (cx - x1) * k, y0 + (cy - y0) * k, y1 + (cy - y1) * k
    r = np.random.default_rng(int(t * 30)); g = [(w / 2 + (h / 2 - yv) * .34, yv) if ng else (yv, h / 2 + (w / 2 - yv) * .30) for yv in np.linspace(0, h if ng else w, 15)]; g = [(a + (r.normal(0, 7) if ng else 0), b + (0 if ng else r.normal(0, 7))) for a, b in g]; day = (4 + 5 * kep(s / .8)) * (1 - lao)
    if day > .5: sang(im, (0, 0, w - 1, h - 1), lambda m, ox, oy: [ve.net(m, (p[0] - ox, p[1] - oy), (q[0] - ox, q[1] - oy), 255, day) for p, q in zip(g, g[1:])], (255, 236, 196), .95, 22)
    for (x, y, ben) in ((x0, y0, 0), (x1, y1, 1)):
        x, y = x + rung * math.sin(61 * t + ben), y + rung * math.cos(53 * t); loe(im, x, y, R * 1.9, (255, 130, 90) if ben == 0 and mon != "co-vua" else (255, 226, 170) if ben == 0 else (120, 180, 255), .42)
        if lao > 0: [ve.dan(im, quan_ve.mat(mon, "K", ben, u10), x - ((cx - x0 if ben == 0 else cx - x1) * .10 * j if ng else 0), y - (0 if ng else (cy - y0 if ben == 0 else cy - y1) * .10 * j), 1, .18) for j in (3, 2, 1)]
        ve.dan(im, quan_ve.bong(mon, "K", ben, u10), x + 12, y + 20, 1, .8); ve.dan(im, quan_ve.mat(mon, "K", ben, u10), x, y)
    c = t - MOC["chem"]
    if c > -.03: nhat(im, w / 2, h / 2, R * 1.7, 62, 1.5, .18, (c + .03) / .34, (255, 206, 96), .17); nhat(im, w / 2, h / 2, R * 1.7, -52, 1.5, -.18, (c + .01) / .34, (170, 220, 255), .17); tia_lua(im, w / 2, h / 2, R * 1.5, c, (255, 226, 150), 5, 60, None, 1, 2.2, .5)
    if c > 0: im = cv2.addWeighted(im, 1 - kep(c / .15) ** 1.3, np.full_like(im, 255), kep(c / .15) ** 1.3, 0)
    return im


@lru_cache(4)
def _co_ten(w, h):
    """Cỡ chữ tên kênh: to hết mức mà vẫn chừa lề hai bên."""
    return next(c for c in range(226 if w > h else 236, 60, -4) if _chu(TEN_KENH, c, VANG).shape[1] / 2 - 100 <= w * (.62 if w > h else .86))


def canh_ten(mon, w, h, t):
    """Ánh sáng tan, bàn cờ hiện ra, quân rơi vào chỗ, tên kênh đóng xuống giữa trời."""
    s = t - MOC["ban"]; ng = w > h; e = ra(kep(s / 1.5)); m = May((0, -12.4 - 1.5 * e if ng else -15.5 - 1.6 * e, 7.0 + .5 * e if ng else 11.5 + .5 * e), (0, 2.5 if ng else 1.6, 0), (1.18 * h if ng else .85 * h), w, h); vy = m.chieu(m.C + np.array([0, 1, 0]) * 60)[1]; im = _phong(mon, w, h, chan_troi=h * (.46 if ng else .40), phong=1.06, toi=.86); _ban3d(im, m, mon); rng_ = np.random.default_rng(3); ds = _doi_hinh(mon)
    for i in sorted(range(len(ds)), key=lambda i: -m.sau((ds[i][2], ds[i][3], 0))):
        ma, b, x, y = ds[i]; c = .02 + .010 * ((i * 7) % len(ds)); q = kep((s - c) / .20); z = 5.5 * (1 - q) ** 2 if q < 1 else .16 * abs(math.sin(math.pi * kep((s - c - .20) / .12))); q > 0 and _quan3d(im, m, mon, "X" if mon == "co-up" and ma != "K" else ma, b, x, y, z, al=kep(q * 3))
    im = cv2.multiply(im, _vien(w, h), scale=1 / 255); cy = h * (.180 if ng else .215); co = _co_ten(w, h); d = t - MOC["ten"]
    if d > -.10:
        a = kep((d + .10) / .10)
        for i in range(7): khoi(im, w / 2 + (i - 3) * co * .62, cy + co * .05 * (-1) ** i, co * (.75 + .25 * kep(d / .3)), (14, 10, 14), .52 * a, i + 3, .25 * t)
        if d > 0: [tia_lua(im, w / 2 + sg * (_chu(TEN_KENH, co, VANG).shape[1] / 4 - 20), cy + co * .05, co * 1.0, d, VANG, 8 + sg, 26, 0 if sg > 0 else 180, .9, 2.0, .6) for sg in (-1, 1)]
        ve.dan(im, _chu(TEN_KENH, co, VANG), w / 2, cy, 1 + .9 * (1 - a) ** 2 - .03 * math.sin(math.pi * kep(d / .12)), a)
        if 0 < d: loe(im, w / 2, cy, co * 2.6, (255, 226, 150), .55 * kep(1 - d / .20))
        q = kep((d - .30) / .5)          # một vệt sáng quét qua chữ
        if 0 < q < 1: k = _chu(TEN_KENH, co, VANG); H, W = k.shape[:2]; x = np.arange(W // 2)[None] - (q * 1.3 - .15) * W / 2; y = np.arange(H // 2)[:, None] * .35; dai = np.exp(-((x + y) / (co * .16)) ** 2) * cv2.resize(k[..., 0], (W // 2, H // 2)) / 255; ve.cong_mat_na(im, int(w / 2 - W / 4), int(cy - H / 4), dai.astype(np.float32), (255, 250, 230), .85)
    d = t - MOC["mon"]
    if d > -.06: a = muot(kep((d + .06) / .14)); y = cy + co * .80; k = _chu(TEN_MON[mon], 62 if ng else 60, (255, 246, 226), "B", 13); W = k.shape[1] / 2 - 100; ve.dan(im, k, w / 2, y, 1.15 - .15 * a, a); [cv2.line(im, (int(w / 2 + sg * (W / 2 + 26)), int(y)), (int(w / 2 + sg * (W / 2 + 26 + 150 * a)), int(y)), VANG, 2, cv2.LINE_AA) for sg in (-1, 1)]
    return im if s > .20 else cv2.addWeighted(im, kep(s / .20), np.full_like(im, 255), 1 - kep(s / .20), 0)


def _mot(mon, w, h, t):
    c = _canh(t); return canh_trang(mon, w, h, t) if c == 0 else canh_tuong(mon, w, h, t, c - 1) if c <= 4 else canh_xung(mon, w, h, t) if c == 5 else canh_doi_mat(mon, w, h, t) if c == 6 else canh_ten(mon, w, h, t)


def khung(mon, kho, t):
    """Khung hình tại giây t. Lúc chuyển động nhanh thì trộn hai thời điểm sát nhau cho có nhòe."""
    w, h = KHO[kho]; nhanh = any(0 <= t - c < .22 for c in MOC["tuong"]) or 5.7 < t < 7.1 or 8.02 < t < 8.33; im = _mot(mon, w, h, t)
    if nhanh: t2 = t + .45 / FPS; im = cv2.addWeighted(im, .55, _mot(mon, w, h, t2), .45, 0) if _canh(t2) == _canh(t) else im
    if t < MOC["ban"]:
        im = cv2.multiply(im, _vien(w, h), scale=1 / 255); a = muot(kep((t - .5) / .4)) * (1 - kep((t - (8.2 if w > h else 7.1)) / .1))
        if a > 0: ve.dan(im, _chu(f"{TEN_KENH} · {TEN_MON[mon].capitalize()}", 30 if w > h else 32, (255, 232, 186), "B"), w / 2, h * (.050 if w > h else .088), 1, .85 * a)
    return im if t < GIAY - .10 else cv2.convertScaleAbs(im, alpha=kep((GIAY - t) / .10) * .9 + .1)


def _canh(t): return sum(t >= c - 1e-6 for c in (*MOC["tuong"], MOC["xung"], MOC["doi_mat"], MOC["ban"]))


# ---------------------------------------------------------------- nhạc và tiếng
def _ken(tan, d, sang_=.5, hat=7):
    """Kèn đồng: nhiều răng cưa lệch nhau qua bộ lọc mở dần."""
    from scipy.signal import sawtooth
    r = T.rng(hat); t = T.giay(d); x = sum(sawtooth(2 * np.pi * f * (1 + k) * t + r.random()) for f in tan for k in (-.004, 0, .005)); n = len(t); e = np.minimum(1, t / .08) * np.minimum(1, (d - t) / min(.45, d * .5)); return T.chuan(T.lp(x * e, 900 + 2500 * sang_)) * (.8 + .2 * np.minimum(1, t / .3))


def _rang(tan, hat=5):          # dây kéo ngắn
    t = T.giay(.19); return T.chuan(T.lp(sum((t * tan * k) % 1 * 2 - 1 for k in (.997, 1, 1.004)), 2600)) * np.exp(-t * 12) * np.minimum(1, t / .004)


def nhac_hieu(mon):
    """Nhạc 10 giây, 150 nhịp một phút. Cờ tướng: tranh ngũ cung, trống trận, cồng. Cờ úp: tim đập, dây lạc giọng, tiếng hút ngược. Cờ vua: kèn đồng và dây kéo."""
    o = np.zeros((2, int((GIAY + 1.6) * T.SR))); dat = lambda x, t, g, pan=0.0: T.dat(o, x, t * T.SR, g, pan); re, b = 146.83, .4; bac = (0, 3, 5, 7, 10); cung = lambda k: re * 2 ** ((bac[k % 5] + 12 * (k // 5)) / 12)
    hop = {"co-tuong": [(0, 73.4, 110, 146.8), (1.6, 73.4, 110, 174.6), (3.2, 65.4, 98, 130.8), (4.8, 73.4, 110, 146.8), (6.4, 55, 110, 164.8)], "co-up": [(0, 73.4, 77.8, 110), (1.6, 73.4, 103.8, 146.8), (3.2, 69.3, 103.8, 138.6), (4.8, 73.4, 110, 155.6), (6.4, 55, 77.8, 155.6)], "co-vua": [(0, 73.4, 146.8, 220), (1.6, 58.3, 116.5, 174.6), (3.2, 65.4, 130.8, 196), (4.8, 73.4, 146.8, 220), (6.4, 55, 110, 164.8)]}[mon]
    for t, *ch in hop: dat(_ken(ch, 1.72 if t < 6 else .86, .25 + .07 * t, int(10 * t) + 3), t, {"co-tuong": .30, "co-up": .26, "co-vua": .42}[mon] + .03 * t)
    for i in range(int(7.1 / (b / 2))):
        t = i * b / 2; g = .15 + .024 * t
        if mon == "co-tuong": k = (0, 4, 5, 7, 9, 7, 5, 4)[i % 8] + (5 if t >= 4.8 else 0); dat(am_thanh._day(cung(k), .9, .6, i % 50), t, g * 1.9, -.35 if i % 2 else .35)
        elif mon == "co-vua": goc = [c[2] for c in hop if c[0] <= t + 1e-6][-1]; dat(_rang(goc * (2, 3, 4, 3)[i % 4] / (1 if goc < 130 else 1)), t, g * 1.3, -.3 if i % 2 else .3)
        elif i % 2 == 0 or t >= 4.8: dat(am_thanh._day(cung((0, 7, 1, 8, 0, 9, 3, 6)[(i // 2) % 8] + (5 if i % 3 == 0 else 0)) * (1.0595 if i % 8 == 6 else 1), 1.1, .3, i % 50), t, g * 1.6, .5 * math.sin(i))
    trong = lambda t, g, f0=128: dat(am_thanh._trong(.95, f0, 50), t, g); nhip = [0, 1.6, 2.4, 3.2, 4.0, 4.4] + [4.8 + k * b / 2 for k in range(8)] + [6.4, 6.6, 6.8, 7.0]
    if mon == "co-up": [(trong(t, .42, 92), trong(t + .17, .28, 84)) for t in (.1, .9, 1.7, 2.5, 3.3, 4.1, 7.35, 7.75)]
    for t in nhip: trong(t, .55 if t in (0, 1.6, 4.8, 6.4) else .30 + .03 * t, 140)
    hut = T.hp(T.rng(2).normal(size=int(.9 * T.SR)), 500) * np.linspace(0, 1, int(.9 * T.SR)) ** 3; dat(T.chuan(hut), .68, .20); dat(T.chuan(hut), 3.88, .22); dat(T.chuan(hut[:int(.3 * T.SR)] if False else hut[-int(.34 * T.SR):]), 7.98, .30)          # hơi hút ngược trước mỗi lần chuyển
    for t, ch, g, d in ((MOC["ten"], (73.4, 146.8, 174.6), .70, .46), (MOC["mon"], (73.4, 146.8, 220, 293.7), .92, 2.2)): dat(_ken(ch, d, .85, int(100 * t)), t, g * (1 if mon == "co-vua" else .72)); trong(t, .95, 160)
    dat(am_thanh._cong(3.2, 98 if mon != "co-up" else 82), MOC["mon"], .46 if mon != "co-vua" else .20); mon != "co-vua" and [dat(am_thanh._day(cung(k), 1.8, .7, 40 + k), MOC["mon"] + .05 * j, .42, -.4 + .2 * j) for j, k in enumerate((5, 7, 9, 10, 12))]
    return o


def tieng_dong(mon):
    o = np.zeros((2, int((GIAY + 1.6) * T.SR))); dat = lambda x, t, g, pan=0.0: T.dat(o, x, t * T.SR, g, pan); nhom = "co-vua" if mon == "co-vua" else "co-tuong"
    gio = T.chuan(T.bp(T.rng(9).normal(size=int(2.4 * T.SR)), 130, 760)) * np.sin(np.pi * np.linspace(0, 1, int(2.4 * T.SR))); dat(gio, 0, .30)
    for k, (c, (ma, ben, _)) in enumerate(zip(MOC["tuong"], VAO[mon])):
        t = c + MOC["giang"]; x = T.tao(f"an-{nhom}-{ma}", k); x = x * np.interp(np.arange(x.shape[1]) / T.SR, [0, .16, .30, 1.25, 1.7], [0, .5, 1, 1, 0]); dat(x, t - T.HIT / T.SR, .95 * am_thanh.db(T.BU.get(f"an-{nhom}-{ma}", 0) / 2)); dat(T.trong_tran(k + 3), t, .62)
        if mon == "co-up" and ma != "X": dat(T.tao(f"hien-{ma}", k), t + .08, .50)
    d = MOC["xung"]; dat(T.linh_ho(41, 60, 1.9), d + .05, .62); dat(T.vo_chay(5), d, .40, (-.7, 0)); dat(T.vo_chay(6), d + .5, .46, (.7, 0)); dat(T.vo_chay(8), d + .95, .52, (-.6, .2)); dat(T.xe_lan(1.5, 7) if mon != "co-vua" else T.banh_sat(1.5, 7), d + .1, .40, (-.5, .5)); dat(T.ngua_hi(12) if mon != "co-vua" else T.chien_ma(12), 5.45, .42, .4); mon != "co-up" and dat(T.voi_rong(15) if mon != "co-vua" else T.voi_chien(15), 5.0, .34, -.5)
    for j, t in enumerate(MOC["cham"]): dat(T.guom(70 + j, .85 + .1 * j), t, .60, (-1) ** j * .4); dat(T.va("khien", 80 + j), t, .42, (-1) ** j * .3); dat(T.va("dat", 90 + j), t, .34); j == 2 and dat(T.no(4), t, .55)
    dat(T.tuot_guom(21, .40), 7.30, .44, -.6); dat(T.tuot_guom(22, .40), 7.62, .44, .6); c = MOC["chem"]; dat(T.guom(23, 1.45), c, 1.0); dat(T.guom(24, .92), c + .03, .55, .2); dat(T.no(25), c, .90); dat(T.trong_tran(26), c, .80)
    for j in range(10): dat(T.va("khien", 120 + j) if mon != "co-vua" else T.buoc_thep(120 + j, 1.2), MOC["ban"] + .20 + .030 * j, .22, (j - 5) / 7)
    dat(T.no(31), MOC["ten"], .42); return o


def nhac_tep(mon, tep):
    """Trộn nhạc với tiếng động, cắt đúng 10 giây, đưa về mức phát sóng của kênh."""
    x = .80 * nhac_hieu(mon) + .78 * tieng_dong(mon); n = GIAY * T.SR; x = x[:, :n]; k = int(.35 * T.SR); x[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; x = np.tanh(1.15 * x / np.abs(x).max() * 1.5) / 1.5; tho = Path(tep).with_suffix(".tho.wav"); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(T.SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(tho)], stdin=subprocess.PIPE); p.communicate(x.T.astype(np.float32).tobytes()); return am_thanh.chuan_am(tho, tep)


# ---------------------------------------------------------------- dựng và gắn
def _manh_hinh(v):
    mon, kho, a, b, f = v; w, h = KHO[kho]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS), str(f)], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(khung(mon, kho, i / FPS).tobytes())
    p.stdin.close(); return p.wait()


def dung(mon, kho, ra_=None, tien_trinh=None):
    """Dựng một bản intro, trả (tệp, số đo âm)."""
    o = Path(ra_ or GOC / "ra/intro"); lam = o / f"lam-{mon}-{kho}"; lam.mkdir(parents=True, exist_ok=True); n = GIAY * FPS; k = tien_trinh or os.cpu_count() or 1; b = 50; viec = [(mon, kho, a, min(a + b, n), lam / f"{a:04d}.mp4") for a in range(0, n, b)]; _mat_ban(mon)
    with mp.get_context("spawn").Pool(min(k, len(viec))) as pool:
        if any(pool.imap(_manh_hinh, viec)): raise am_thanh.LoiStudio("intro", "ffmpeg không ghi được hình")
    (lam / "ds.txt").write_text("".join(f"file '{v[4].name}'\n" for v in viec)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lam / "ds.txt"), "-c", "copy", str(lam / "hinh.mp4")], check=True); d = nhac_tep(mon, lam / "tieng.wav"); f = o / f"intro-{mon}-{kho}.mp4"; am_thanh.ghep(lam / "hinh.mp4", lam / "tieng.wav", f); return f, d


def doi_srt(s, giay=GIAY):
    """Lùi mọi mốc phụ đề thêm số giây của intro."""
    def doi(m): g = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + giay; return f"{g // 3600:02d}:{g // 60 % 60:02d}:{g % 60:02d},{m[4]}"
    return re.sub(r"(\d\d):(\d\d):(\d\d),(\d\d\d)", doi, s)


def _dau_hieu(f):
    """Dấu của bộ tham số nén (SPS, PPS). Hai đoạn cùng dấu thì nối thẳng được, không phải nén lại."""
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_data_hash", "md5", "-show_entries", "stream=extradata_hash,time_base,width,height,r_frame_rate", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout.strip()


def _noi_thang(intro, video, ra_):
    """Nén riêng 10 giây intro theo đúng tham số của phim rồi nối hình không nén lại: nhanh hơn nhiều, hình phim giữ nguyên bản đã qua QA. Trả False khi hai đoạn không cùng bộ tham số."""
    from .dung_hinh import CHAT_LUONG
    import tempfile
    with tempfile.TemporaryDirectory(dir=Path(ra_).parent) as d:
        d = Path(d); dich = _dau_hieu(video)
        for pre, crf in dict.fromkeys(tuple(v) for v in (CHAT_LUONG["chuan"], *CHAT_LUONG.values())):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(intro), "-an", "-vf", "setsar=0,format=yuv420p", "-c:v", "libx264", "-preset", pre, "-crf", str(crf), "-threads", "2", "-g", str(FPS * 2), "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS), str(d / "mo.mp4")], check=True)
            if _dau_hieu(d / "mo.mp4") == dich: break
        else: return False
        (d / "ds.txt").write_text(f"file '{d / 'mo.mp4'}'\nfile '{Path(video).resolve()}'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(d / "ds.txt"), "-map", "0:v", "-c", "copy", str(d / "hinh.mp4")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d / "hinh.mp4"), "-i", str(intro), "-i", str(video), "-filter_complex", f"[1:a]apad,atrim=0:{GIAY},asetpts=N/SR/TB[a];[a][2:a]concat=n=2:v=0:a=1[x]", "-map", "0:v", "-map", "[x]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", str(ra_)], check=True)
    return True


def gan(intro, video, ra_, srt=None):
    """Nối intro vào đầu video. Cùng bộ tham số nén thì nối thẳng, khác thì mã hóa lại một lần; video gốc giữ nguyên."""
    if not _noi_thang(intro, video, ra_):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(intro), "-i", str(video), "-filter_complex", "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[a][0:a][b][1:a]concat=n=2:v=1:a=1[v][x]", "-map", "[v]", "-map", "[x]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", str(ra_)], check=True)
    if srt: Path(ra_).with_suffix(".srt").write_text(doi_srt(Path(srt).read_text("utf-8")), "utf-8")
    return ra_


def kho_intro(mon, kho):
    """Tệp intro dùng chung. Chưa có, hoặc mã vẽ hay mã tiếng đã đổi, thì dựng lại một lần rồi cất trong kho tạm."""
    import hashlib
    h = hashlib.sha256(f"{TEN_KENH}{MOC}{VAO}".encode()); [h.update((GOC / f).read_bytes()) for f in ("studio/mo_dau.py", "studio/don_danh.py", "studio/tieng_tran.py", "studio/quan_ve.py", "ban-co/ban.py", "ban-co/quan.py")]; f = CACHE / "intro" / f"{mon}-{kho}-{h.hexdigest()[:12]}.mp4"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True); g, _ = dung(mon, kho, CACHE / "intro/lam"); tam = f.with_suffix(f".{os.getpid()}.mp4"); tam.write_bytes(Path(g).read_bytes()); tam.replace(f)
    return f


def gan_video(nguon, ra_=None, srt=None, mon=None):
    """nguon là thư mục một video đã dựng, hoặc tệp mp4 kèm mã môn. Ghi bản để đăng riêng ra, không đụng bản đã qua QA."""
    from . import doc, ghi
    n = Path(nguon)
    if n.is_dir(): m = doc(n / "manifest.json"); mon, v, srt, ra_ = m["mon"], n / "video.mp4", srt or n / "subtitle.srt", ra_ or n / "ban-dang.mp4"
    else: v, ra_ = n, ra_ or n.with_name(n.stem + "-co-intro.mp4")
    if mon not in TEN_MON: raise am_thanh.LoiStudio("intro", "phải cho biết môn cờ bằng --mon")
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(v)], capture_output=True, text=True, check=True).stdout.strip().split(",")); gan(kho_intro(mon, "ngang" if w > h else "doc"), v, ra_, srt)
    if n.is_dir() and (n / "seo.json").exists(): ghi(Path(ra_).with_name(Path(ra_).stem + "-seo.json"), doi_seo(doc(n / "seo.json")) | {"tep": {"video": Path(ra_).name, "phu_de": Path(ra_).with_suffix(".srt").name, "anh_bia": "thumbnail.jpg"}})
    return ra_


def doi_seo(x, giay=GIAY):
    """Mốc chương lùi theo intro, trừ mốc 0:00 vì YouTube bắt chương đầu phải ở đó."""
    def lui(t): g = sum(int(v) * 60 ** i for i, v in enumerate(t.split(":")[::-1])); g += giay if g else 0; return f"{g // 3600}:{g // 60 % 60:02d}:{g % 60:02d}" if g >= 3600 else f"{g // 60}:{g % 60:02d}"
    return x | {"mo_ta": re.sub(r"(?m)^\d{1,2}(?::\d{2}){1,2}(?= )", lambda m: lui(m[0]), x["mo_ta"]), "chuong": [c | {"t": lui(c["t"])} for c in x.get("chuong", [])]} | ({"thoi_luong_giay": round(x["thoi_luong_giay"] + giay, 1)} if x.get("thoi_luong_giay") else {})
