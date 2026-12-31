"""Vẽ quân cờ (Piece Renderer): 12 mẫu cờ vua, 14 mẫu cờ tướng, 2 mẫu quân úp. Mỗi mẫu tách riêng mặt quân và bóng để nhấc, lật, ăn được."""
from functools import lru_cache

import ban
import cv2
import numpy as np
import quan as qv
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

from . import cau_hinh, ve

DO, DEN = (168, 26, 20), (20, 28, 40)


@lru_cache(4)
def van_go(n):
    """Vân gỗ rất nhẹ. Mọi quân dùng chung một vân, nên quân úp không có dấu riêng nào để nhận ra."""
    r = np.random.default_rng(7); y, x = np.mgrid[0:n, 0:n] / n; g = gaussian_filter(r.standard_normal((n, n)), (n * .012, n * .22)); g /= g.std(); w = np.sin((y * 15 + .9 * gaussian_filter(r.standard_normal((n, n)), n * .12) * n * .3 / 10 + x * .8) * 2 * np.pi)
    return 1 + cau_hinh("giao-dien")["van_go"] * np.clip(.55 * g + .45 * w, -2, 2)


def _dia(ma, ben, r):
    """Quân gỗ nhân sẵn alpha: vẽ trên nền đen và nền trắng rồi suy ra độ trong."""
    n = 2 * r + 24 * ban.Z; c = n // 2; ra = []
    for nen in (0, 255):
        im = Image.new("RGB", (n, n), (nen,) * 3); ch = None if ma == "X" else (ban.BLK if ben else ban.RED)[ma]; muc = ((20, 26, 36) if ben else (178, 26, 22)) if ma == "X" else (DEN if ben else DO)
        ban.disc(im, c, c, r, ban.CREAM, muc, ch=ch, bong=False, van=van_go(2 * r)); ra.append(np.asarray(im).astype(np.float32))
    a = 255 - (ra[1] - ra[0]).mean(-1); a[a < 2] = 0; return np.dstack([np.minimum(ra[0], a[..., None]), a]).round().astype(np.uint8)


@lru_cache(256)
def mat(mon, ma, ben, u10):
    """Mặt quân gấp đôi cỡ thật. u10: cạnh ô nhân 10 (để làm khóa cache)."""
    u = u10 / 10 * ban.Z
    if mon != "co-vua": return _dia(ma, ben, int(u * .452))
    T = int(u * 1.02); im = qv.piece(ma, not ben, T); n = T + 8; k = Image.new("RGBA", (n, n)); k.paste(im, (4, 4)); return ve.nhan_alpha(k)


@lru_cache(256)
def bong(mon, ma, ben, u10):
    """Bóng đổ, tách riêng: quân nhấc cao thì bóng rời ra và nhạt đi."""
    u, Z = u10 / 10 * ban.Z, ban.Z; g = 20 * Z
    if mon == "co-vua": m = mat(mon, ma, ben, u10)[..., 3]; al, mo = .38, 4 * Z
    else: r = int(u * .452); n = 2 * r + 24 * Z; k = Image.new("L", (n, n)); ImageDraw.Draw(k).ellipse([n // 2 - r, n // 2 - r, n // 2 + r, n // 2 + r + 5 * Z], fill=255); m, al, mo = np.asarray(k), .80, 6 * Z
    m = cv2.copyMakeBorder(m, g, g, g, g, cv2.BORDER_CONSTANT); m = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(mo))); return np.dstack([np.zeros((*m.shape, 3), np.uint8), (m * al).astype(np.uint8)])


def ve_quan(img, bc, q, x, y, sc=1.0, cao=0.0, al=1.0, sx=1.0, goc=0.0, ma=None):
    """Vẽ một quân tại (x, y). cao: 0 đặt trên bàn, 1 nhấc cao nhất."""
    k = (bc.mon, ma or q.ma, q.ben, int(round(bc.u * 10))); lech = (4 if bc.mon == "co-vua" else 8) + 16 * cao
    ve.dan(img, bong(*k), x + 7 * cao, y + lech, sc * (1 + .06 * cao), al * (1 - .42 * cao), sx, goc); ve.dan(img, mat(*k), x, y - (bc.u * .012 if bc.mon == "co-vua" else 0) - 10 * cao, sc, al, sx, goc)


def lop_quan(bc, the, bo=()):
    """Cả bàn quân đứng yên gộp thành một lớp trong suốt cỡ khung hình bàn, dán một lần cho nhanh."""
    x0, y0, x1, y1 = bc.hop(12); den, trang = np.zeros((y1 - y0, x1 - x0, 3), np.uint8), np.full((y1 - y0, x1 - x0, 3), 255, np.uint8)
    for o, q in sorted(the.items(), key=lambda k: (-k[0][1], k[0][0])):
        if q.so in bo: continue
        x, y = bc.tam(o)
        for im in (den, trang): ve_quan(im, bc, q, x - x0, y - y0)
    return den, cv2.subtract(trang, den)          # màu nhân sẵn, và phần nền còn lọt qua (255 - alpha)


def bieu_tuong(mon, ma, ben, r):
    """Quân cỡ nhỏ cho bảng 'Đã bắt', nhân sẵn alpha, đúng cỡ thật."""
    m = mat(mon, ma, ben, 1000); n = int(r * 2 * m.shape[0] / (2 * int(200 * .452))) if mon != "co-vua" else int(r * 2.3); return cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA)
