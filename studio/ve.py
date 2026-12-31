"""Đồ nghề vẽ chung: dán quân có bóng, pha sáng, nét mảnh khử răng cưa, chữ. Ảnh là mảng RGB uint8, quân là RGBA nhân sẵn alpha."""
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

cv2.setNumThreads(1)          # mỗi tiến trình một luồng, song song hóa bằng nhiều tiến trình


def nhan_alpha(im):
    """PIL RGBA thành mảng nhân sẵn alpha."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return np.clip(a + .5, 0, 255).astype(np.uint8)


def tron(roi, p, al=1.0):
    """Dán p (RGBA nhân sẵn) lên roi tại chỗ."""
    if al < 1: p = cv2.convertScaleAbs(p, alpha=al)
    a = 255 - p[..., 3]; cv2.add(cv2.multiply(roi, cv2.merge([a, a, a]), scale=1 / 255), p[..., :3], dst=roi)


def cat(img, x0, y0, w, h):
    """Giao của khung (x0, y0, w, h) với ảnh: trả vùng ảnh và phần tương ứng của miếng dán."""
    H, W = img.shape[:2]; a, b, c, d = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    return None if a >= c or b >= d else (img[b:d, a:c], (slice(b - y0, d - y0), slice(a - x0, c - x0)))


def dan(img, spr, cx, cy, sc=1.0, al=1.0, sx=1.0, goc=0.0, z=2):
    """Dán quân (vẽ gấp z lần) sao cho tâm rơi đúng (cx, cy) tới phần lẻ điểm ảnh. sx: bóp ngang khi lật; goc: độ xoay."""
    if al <= .003: return
    h, w = spr.shape[:2]; k = sc / z; co, si = np.cos(np.radians(goc)), np.sin(np.radians(goc)); rw, rh = (w * k * abs(co) * abs(sx) + h * k * abs(si)) / 2 + 2, (h * k * abs(co) + w * k * abs(si)) / 2 + 2
    x0, y0 = int(np.floor(cx - rw)), int(np.floor(cy - rh)); W, H = int(np.ceil(cx + rw)) - x0, int(np.ceil(cy + rh)) - y0; g = cat(img, x0, y0, W, H)
    if g is None or W < 2 or H < 2: return
    a, b, c, d = k * sx * co, -k * si, k * sx * si, k * co; mx, my = (w - 1) / 2, (h - 1) / 2; M = np.float32([[a, b, cx - x0 - a * mx - b * my], [c, d, cy - y0 - c * mx - d * my]])
    tron(g[0], cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR if k >= .35 else cv2.INTER_AREA)[g[1]], al)


@lru_cache(64)
def quang(d, mem=2.2):
    """Đốm sáng tròn cạnh d, 0 tới 1."""
    y, x = (np.mgrid[0:d, 0:d] + .5) / d * 2 - 1; r = np.clip(1 - np.hypot(x, y), 0, 1); return (r ** mem).astype(np.float32)


def loe(img, cx, cy, r, mau, manh=1.0, mem=2.2):
    """Cộng ánh sáng tròn bán kính r."""
    d = max(8, int(r * 2) // 4 * 4)
    if manh <= .004 or (g := cat(img, int(cx - d / 2), int(cy - d / 2), d, d)) is None: return
    q = quang(d, mem)[g[1]]; cv2.add(g[0], cv2.convertScaleAbs(q[..., None] * np.float32(mau) * manh), dst=g[0])


def cong_mat_na(img, x0, y0, m, mau, manh=1.0):
    """Cộng ánh sáng theo mặt nạ m (0 tới 1)."""
    g = cat(img, x0, y0, m.shape[1], m.shape[0])
    if g: cv2.add(g[0], cv2.convertScaleAbs(m[g[1]][..., None] * np.float32(mau) * manh), dst=g[0])


def nen_net(img, hop, ham, al):
    """Vẽ lên bản sao của vùng hop rồi hòa vào ảnh với độ đậm al. ham(vùng, ox, oy) tự vẽ."""
    if al <= .004: return
    x0, y0, x1, y1 = hop; g = cat(img, int(x0), int(y0), int(x1 - x0) + 1, int(y1 - y0) + 1)
    if g is None: return
    ox, oy = max(int(x0), 0), max(int(y0), 0); c = g[0].copy(); ham(c, ox, oy); cv2.addWeighted(c, al, g[0], 1 - al, 0, dst=g[0])


S = 4; Q = 1 << S          # vẽ nét với 4 bit lẻ điểm ảnh
diem = lambda *p: tuple(int(round(v * Q)) for v in p)
def net(c, p, q, mau, day): cv2.line(c, diem(*p), diem(*q), mau, max(1, int(round(day))), cv2.LINE_AA, S)
def da_giac(c, ps, mau): cv2.fillPoly(c, [np.int32([diem(*p) for p in ps])], mau, cv2.LINE_AA, S)
def vong(c, o, r, mau, day): cv2.circle(c, diem(*o), int(round(r * Q)), mau, max(1, int(round(day))) if day > 0 else -1, cv2.LINE_AA, S)


def chu(d, x, y, t, f, mau, neo="mm", bong=None):
    if bong: d.text((x + bong, y + bong), t, font=f, fill=(0, 0, 0, 200), anchor=neo)
    d.text((x, y), t, font=f, fill=mau, anchor=neo)


def giam(im): return np.asarray(im.resize((im.width // 2, im.height // 2), Image.LANCZOS))
