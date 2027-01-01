"""Đòn ăn quân riêng của từng quân (Capture Effects) và cách quân bị ăn vỡ ra. Vẽ bằng công thức, không dùng ảnh ngoài.

Mã: dấu móng ngựa chạy theo đường đi, bụi tung, một nhát gươm. Xe: hai vệt bánh, tia lửa, cú húc. Pháo: lửa nòng, khói đạn, nổ tung, vết cháy.
Tượng: dấu chân voi, đất nứt, hai vòng bụi. Sĩ: hai nhát chéo. Tốt: mũi giáo xuyên, lửa khiên. Tướng, Vua: một nhát đại đao và quầng vàng.
Hậu: hai vành gươm. Quân úp: khói phục binh, nhát gươm trắng, không cho biết nó là quân gì.

Hiệu ứng: {"ten": "don-N", "tu", "den", "o", "t0", "t1", "cham", "mau", "hat"}. Mọi hàm chỉ phụ thuộc thời điểm nên dựng lại khung nào cũng giống hệt."""
import math
from functools import lru_cache

import cv2
import numpy as np

from . import quan_ve, ve

kep = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
muot = lambda x: x * x * x * (x * (6 * x - 15) + 10)
ra = lambda x: 1 - (1 - x) ** 3

TEN = {"don-N": "Mã: vó ngựa và gươm", "don-R": "Xe: vệt bánh và cú húc", "don-C": "Pháo: nổ tung", "don-B": "Tượng: voi dậm nứt đất", "don-A": "Sĩ: hai nhát chéo", "don-P": "Tốt: mũi giáo xuyên", "don-K": "Tướng, Vua: đại đao", "don-Q": "Hậu: hai vành gươm", "don-X": "Quân úp: phục binh"}
SAU = .75          # giây hiệu ứng còn lại sau lúc chạm
KIEU = {"C": "no", "R": "no", "B": "dam"}          # quân đánh kiểu nào thì quân bị ăn vỡ kiểu đó; còn lại là chẻ đôi


# ---------------------------------------------------------------- đồ nghề
@lru_cache(8)
def _nhieu(hat, n=256):
    """Nhiễu mây nhiều tầng, 0 tới 1."""
    r = np.random.default_rng(hat); s = np.zeros((n, n), np.float32)
    for k, a in ((4, 1), (8, .6), (16, .36), (32, .2), (64, .1)): s += a * cv2.resize(r.random((k + 1, k + 1)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    s -= s.min(); return s / s.max()


@lru_cache(64)
def _luoi(d): y, x = (np.mgrid[0:d, 0:d].astype(np.float32) + .5) / d * 2 - 1; return np.hypot(x, y), np.arctan2(y, x)


def _may(d, hat, pha):
    """Đĩa mây cạnh d: đặc ở giữa, mép lởm chởm theo nhiễu, trôi dần theo pha."""
    b, _ = _luoi(d); N = _nhieu(hat % 5); M = cv2.getRotationMatrix2D((128, 128), 40 * pha + 70 * (hat % 7), 1.25 - .3 * pha); n = cv2.resize(cv2.warpAffine(N, M, (256, 256), borderMode=cv2.BORDER_REFLECT), (d, d), interpolation=cv2.INTER_LINEAR); return np.clip(1.15 - b * 1.25 + (n - .5) * 1.15, 0, 1) * (b < 1), n


def khoi(img, x, y, r, mau, al, hat=1, pha=0.0):
    """Một cuộn khói hoặc bụi."""
    d = max(16, int(r * 2) // 8 * 8)
    if al <= .01 or (g := ve.cat(img, int(x - d / 2), int(y - d / 2), d, d)) is None: return
    h = max(16, d // 2); m, n = _may(h, hat, pha); m = np.clip(m * 1.5, 0, 1) * al; sang = (.62 + .55 * n)[..., None]; p = np.dstack([np.clip(np.float32(mau) * sang, 0, 255) * m[..., None], m * 255]).astype(np.uint8); ve.tron(g[0], cv2.resize(p, (d, d), interpolation=cv2.INTER_LINEAR)[g[1]])


_LUA = ((0, .18, .42, .70, 1.0, 1.25), (70, 176, 244, 255, 255, 255), (16, 44, 112, 196, 238, 252), (8, 10, 22, 66, 160, 232))


def lua(img, x, y, r, q, hat=1, al=1.0):
    """Cầu lửa: trắng ở lõi, vàng, cam rồi đỏ sẫm ở mép, nguội dần theo q."""
    d = max(16, int(r * 2) // 8 * 8)
    if al <= .01 or (g := ve.cat(img, int(x - d / 2), int(y - d / 2), d, d)) is None: return
    h = max(16, d // 2); m, n = _may(h, hat, q); k = np.clip(m * (1.9 - 1.5 * q) - .35 * q * n, 0, 1.25); a = np.clip(k * 3.2, 0, 1) * al * (1 - .55 * q); c = np.dstack([np.interp(k, _LUA[0], x) for x in _LUA[1:]]); p = np.dstack([c * a[..., None], a * 255]).astype(np.uint8); ve.tron(g[0], cv2.resize(p, (d, d), interpolation=cv2.INTER_LINEAR)[g[1]])


def sang(img, hop, ham, mau, manh, mo, loi=(255, 255, 250), dac=1.0):
    """Nét sáng có quầng: ham(mặt nạ, ox, oy) tô trắng hình cần vẽ; quầng lấy màu mau, lõi lấy màu loi."""
    if manh <= .01: return
    x0, y0, x1, y1 = (int(v) for v in hop); b = int(mo * 3) + 2; w, h = x1 - x0 + 2 * b, y1 - y0 + 2 * b; g = ve.cat(img, x0 - b, y0 - b, w, h)
    if g is None: return
    m = np.zeros((h, w), np.uint8); ham(m, x0 - b, y0 - b); s = 4; nho = cv2.GaussianBlur(cv2.resize(m, (max(2, w // s), max(2, h // s)), interpolation=cv2.INTER_AREA), (0, 0), max(.6, mo / s)); q = np.clip(cv2.resize(nho, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255 * 1.7, 0, 1)[g[1]][..., None]; a = m[g[1]].astype(np.float32)[..., None] / 255 * min(1, manh * dac); h_ = q * min(1, manh) * .88; g[0][:] = np.clip((g[0] * (1 - h_) + np.float32(mau) * h_ * 1.06) * (1 - a) + np.float32(loi) * a, 0, 255).astype(np.uint8)          # quầng pha về đúng màu, không cộng sáng, nên vàng vẫn là vàng trên bàn xanh


def loe(img, x, y, r, mau, manh, mem=2.0):
    """Chớp sáng mềm, giữ đúng màu."""
    d = max(8, int(r * 2) // 4 * 4)
    if manh <= .01 or (g := ve.cat(img, int(x - d / 2), int(y - d / 2), d, d)) is None: return
    a = np.clip(ve.quang(d, mem)[g[1]] * 1.25 * min(1, manh), 0, 1)[..., None]; c = np.float32(mau) * (1 - a) + 255 * a; g[0][:] = (g[0] * (1 - a) + c * a).astype(np.uint8)


def nhat(img, x, y, u, goc, dai, cong, q, mau, day=.13, manh=1.0):
    """Một nhát gươm cong. q từ 0 tới 1: lưỡi quét qua trong 40 phần trăm đầu, rồi mảnh dần và tắt."""
    if not 0 < q < 1: return
    k1, k0 = muot(kep(q / .40)), muot(kep((q - .28) / .72)); g = math.radians(goc); co, si = math.cos(g), math.sin(g); P = []
    for i in range(23): k = k0 + (k1 - k0) * i / 22; a = k * 2 - 1; px, py = a * u * dai, -u * cong * (1 - a * a); P.append((x + px * co - py * si, y + px * si + py * co, math.sin(math.pi * i / 22) ** .8 * u * day * (1 - .55 * q) * min(1, (k1 - k0) * 2.2)))
    if k1 - k0 < .10: return
    def ham(m, ox, oy):
        t, d = [], []
        for i, (a, b, w) in enumerate(P): c, e = P[max(i - 1, 0)], P[min(i + 1, 22)]; L = math.hypot(e[0] - c[0], e[1] - c[1]) + 1e-6; nx, ny = -(e[1] - c[1]) / L, (e[0] - c[0]) / L; t.append((a + nx * w - ox, b + ny * w - oy)); d.append((a - nx * w * .35 - ox, b - ny * w * .35 - oy))
        ve.da_giac(m, t + d[::-1], 255)
    R = u * (dai + .3); sang(img, (x - R, y - R, x + R, y + R), ham, mau, manh * (1 - q ** 3), u * .10)


def tia_lua(img, x, y, u, s, mau, hat, n=18, huong=None, toe=1.0, xa=1.5, dai=.55):
    """Tia lửa bắn ra, rơi dần theo trọng lực. s: số giây từ lúc chạm."""
    q = s / dai
    if not 0 < q < 1: return
    r = np.random.default_rng(hat); g = r.uniform(0, 2 * np.pi, n) if huong is None else math.radians(huong) + r.normal(0, toe, n); v = r.uniform(.35, 1, n) * xa * u; L = r.uniform(.06, .20, n) * u; e0, e1 = ra(q), ra(max(0, q - .10)); R = u * (xa + .6)
    def ham(m, ox, oy):
        for i in range(n): cx, cy = math.cos(g[i]), math.sin(g[i]); a = (x + cx * v[i] * e0 - ox, y + cy * v[i] * e0 + .5 * u * q * q - oy); b = (x + cx * (v[i] * e1 - L[i] * (1 - q)) - ox, y + cy * (v[i] * e1 - L[i] * (1 - q)) + .5 * u * max(0, q - .1) ** 2 - oy); ve.net(m, b, a, 255, max(1, u * .030 * (1 - q)))
    sang(img, (x - R, y - R, x + R, y + R), ham, mau, (1 - q) ** .7, u * .05)


def vong_bui(img, x, y, u, q, mau, hat, xa=1.3, al=.55, n=11):
    """Bụi cuộn thành vòng lan ra sát mặt bàn."""
    if not 0 < q < 1: return
    r = np.random.default_rng(hat); R = u * (.35 + xa * ra(q))
    for i in range(n): a = i * 2 * np.pi / n + r.uniform(-.2, .2); khoi(img, x + math.cos(a) * R, y + math.sin(a) * R * .82, u * r.uniform(.26, .42) * (1 + .7 * q), mau, al * (1 - q) ** 1.3, int(hat + i), q)


def vong_song(img, x, y, u, q, mau, r0=.4, r1=1.7, day=.09, manh=.9):
    if not 0 < q < 1: return
    R = u * (r0 + (r1 - r0) * ra(q)); sang(img, (x - R - 4, y - R - 4, x + R + 4, y + R + 4), lambda m, ox, oy: ve.vong(m, (x - ox, y - oy), R, 255, u * day * (1 - q) + 1), mau, manh * (1 - q) ** 1.3, u * .09, dac=.55)


def toi_dan(img, x, y, r, al):
    """Vết tối mềm in trên mặt bàn."""
    d = max(8, int(r * 2) // 4 * 4)
    if al <= .01 or (g := ve.cat(img, int(x - d / 2), int(y - d / 2), d, d)) is None: return
    k = 255 - (ve.quang(d, 1.1)[g[1]] * 255 * al).astype(np.uint8); cv2.multiply(g[0], cv2.merge([k] * 3), dst=g[0], scale=1 / 255)


# ---------------------------------------------------------------- quân bị ăn vỡ ra
@lru_cache(128)
def _manh(mon, ma, ben, u10, kieu, goc15):
    """Cắt chính mặt quân thành mảnh: [(ảnh, lệch tâm x, y)], đơn vị điểm ảnh thật. Quân úp vỡ ra vẫn là gỗ trơn."""
    a = quan_ve.mat(mon, ma, ben, u10); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); cx, cy = (w - 1) / 2, (h - 1) / 2; R = u10 / 10 * .46 * 2
    if kieu == "che": g = math.radians(goc15 * 15); rang = (_nhieu(3)[np.clip((y / h * 255).astype(int), 0, 255), np.clip((x / w * 255).astype(int), 0, 255)] - .5) * R * .10; d = -(x - cx) * math.sin(g) + (y - cy) * math.cos(g) + rang; nhan = (d > 0).astype(np.int8); k = 2
    else: r = np.random.default_rng(5); k = 9 if kieu == "no" else 6; t = np.arange(k - 1) * 2 * np.pi / (k - 1) + r.uniform(-.25, .25, k - 1); px = np.r_[cx, cx + np.cos(t) * R * r.uniform(.52, .72, k - 1)]; py = np.r_[cy, cy + np.sin(t) * R * r.uniform(.52, .72, k - 1)]; nhan = np.argmin((x[..., None] - px) ** 2 + (y[..., None] - py) ** 2, -1).astype(np.int8)
    o = []
    for i in range(k):
        m = (nhan == i) & (a[..., 3] > 8)
        if m.sum() < 30: continue
        ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; p = a[y0:y1, x0:x1].copy(); mm = cv2.GaussianBlur(m[y0:y1, x0:x1].astype(np.uint8) * 255, (3, 3), 0); p = cv2.multiply(p, cv2.merge([mm] * 4), scale=1 / 255); o.append((p, ((x0 + x1 - 1) / 2 - cx) / 2, ((y0 + y1 - 1) / 2 - cy) / 2))
    return o


def ve_vo(img, bc, q, x, y, k, huong, danh, goc):
    """Quân bị ăn tại (x, y), k từ 0 tới 1. huong: véc tơ đơn vị hướng ra đòn; danh: mã quân đánh mà khán giả đang thấy."""
    kieu = KIEU.get(danh, "che"); u = bc.u; e = ra(k); al = 1 - k ** 2.2; hx, hy = huong; ms = _manh(bc.mon, q.ma, q.ben, int(round(u * 10)), kieu, int(round(goc / 15)) % 12)
    if kieu == "che":
        g = math.radians(round(goc / 15) % 12 * 15); nx, ny = -math.sin(g), math.cos(g)
        for i, (p, dx, dy) in enumerate(ms): d = 1 if i else -1; ve.dan(img, p, x + dx + (nx * d * .34 + hx * .30) * u * e, y + dy + (ny * d * .34 + hy * .30) * u * e + u * .10 * k * k, 1 - .12 * e, al, 1, d * 34 * e)
    else:
        xa = .62 if kieu == "no" else .30
        for i, (p, dx, dy) in enumerate(ms): L = math.hypot(dx, dy) or 1; rx, ry = (dx / L, dy / L) if L > u * .08 else (hx, hy); v = xa * (.7 + .5 * ((i * 37) % 10) / 10); ve.dan(img, p, x + dx + (rx * v + hx * .22 * (kieu == "no")) * u * e, y + dy + (ry * v + hy * .22 * (kieu == "no")) * u * e + u * .22 * k * k, 1 - .25 * e, al, 1, (70 if i % 2 else -70) * e * (1 if kieu == "no" else .35))


# ---------------------------------------------------------------- chín đòn
def _duong(bc, e):
    a, b = bc.tam(e["tu"]), bc.tam(e["den"]); return a, b, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), math.dist(a, b)


def _mong(img, x, y, u, goc, mau, al):
    """Dấu móng ngựa: vành hở, in sáng xuống mặt bàn."""
    R = u * .17; hop = (x - R * 1.5, y - R * 1.5, x + R * 1.5, y + R * 1.5); vanh = lambda c, ox, oy, m_, w: cv2.ellipse(c, (int((x - ox) * 16), int((y - oy) * 16)), (int(R * 16), int(R * 13)), goc, -128, 128, m_, max(1, int(u * w)), cv2.LINE_AA, 4); ve.nen_net(img, hop, lambda c, ox, oy: vanh(c, ox, oy, (22, 18, 16), .085), .62 * al); ve.nen_net(img, hop, lambda c, ox, oy: vanh(c, ox, oy, mau, .038), al)


def _ma(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e); d = s + e["cham"] - e["t0"]
    if lop == "duoi":
        for i in range(5):          # móng in lần lượt theo đường phi
            k = (i + .6) / 5.4; tre = (e["cham"] - e["t0"]) * k; al = kep((d - tre) / .05) * kep(1 - (d - tre - .45) / .35); al > 0 and _mong(img, ax + (x - ax) * k - math.sin(math.radians(g)) * u * .13 * (1 if i % 2 else -1), ay + (y - ay) * k + math.cos(math.radians(g)) * u * .13 * (1 if i % 2 else -1), u, g, (255, 196, 104), .75 * al * m)
        for i in range(4): k = i / 4; q = kep((d - (e["cham"] - e["t0"]) * k) / .55); 0 < q < 1 and khoi(img, ax + (x - ax) * k, ay + (y - ay) * k + u * .1, u * (.28 + .30 * q), (196, 176, 142), .40 * (1 - q) * m, int(e["hat"]) + i, q)
        vong_bui(img, x, y, u, s / .62, (204, 184, 150), e["hat"] + 7, 1.05, .5 * m)
    else: nhat(img, x, y, u, g + 64, 1.10, .26, s / .40, mau, .14, m); tia_lua(img, x, y, u, s, (255, 214, 130), e["hat"], 16, g, .8, 1.35)


def _xe(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e); d = s + e["cham"] - e["t0"]; T = e["cham"] - e["t0"]; r = math.radians(g); nx, ny = -math.sin(r), math.cos(r)
    if lop == "duoi":
        k1 = muot(kep(d / T)); al = .60 * kep(d / .08) * kep(1 - (s - .15) / .55) * m
        if al > 0 and L > 4:
            def ray(c, ox, oy):
                for b in (-1, 1):
                    n = max(3, int(L / (u * .11)))
                    for i in range(int(n * k1)): a0, a1 = i / n, (i + .55) / n; ve.net(c, (ax + (x - ax) * a0 + nx * b * u * .22 - ox, ay + (y - ay) * a0 + ny * b * u * .22 - oy), (ax + (x - ax) * a1 + nx * b * u * .22 - ox, ay + (y - ay) * a1 + ny * b * u * .22 - oy), (26, 20, 16), u * .085)
            ve.nen_net(img, (min(ax, x) - u, min(ay, y) - u, max(ax, x) + u, max(ay, y) + u), ray, al)
        toi_dan(img, x, y, u * 1.0, .45 * kep(s / .04) * kep(1 - s / .7) * m); vong_bui(img, x, y, u, s / .6, (190, 172, 146), e["hat"] + 3, .95, .42 * m)
    else:
        if 0 < d and s < .02:          # lửa xẹt dưới bánh lúc đang lao
            k = muot(kep(d / T)); px, py = ax + (x - ax) * k, ay + (y - ay) * k; [tia_lua(img, px + nx * b * u * .25, py + ny * b * u * .25, u, .06 + .09 * ((int(t * 30) * 7 + i) % 3), (255, 190, 90), e["hat"] + int(t * 30) + i, 6, g + 180, .35, .9, .4) for i, b in enumerate((-1, 1))]
        q = s / .32
        if 0 < q < 1:          # nón lực phía trước mũi xe
            cx, cy = x + math.cos(r) * u * .35, y + math.sin(r) * u * .35; R = u * 1.5; w = .9 * (1 - q)
            def non(c, ox, oy): ve.da_giac(c, [(cx - ox + math.cos(r + a) * u * (.25 + 1.05 * ra(q) * k_), cy - oy + math.sin(r + a) * u * (.25 + 1.05 * ra(q) * k_)) for a, k_ in ((-1.15, .75), (-.55, .55), (-.28, 1.0), (0, .62), (.28, 1.0), (.55, .55), (1.15, .75), (0, .05))], 255)
            sang(img, (cx - R, cy - R, cx + R, cy + R), non, (255, 176, 84), w * m, u * .10, (255, 240, 205), .75)
        loe(img, x, y, u * 1.5, (255, 190, 110), .9 * kep(1 - s / .22) * (s >= 0) * m); vong_song(img, x, y, u, s / .42, (255, 190, 110), .3, 1.5, .11, .85 * m); tia_lua(img, x, y, u, s, (255, 200, 110), e["hat"], 26, g, .9, 1.7)


def _phao(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e); d = s + e["cham"] - e["t0"]; T = e["cham"] - e["t0"]; h = int(e["hat"])
    if lop == "duoi":
        toi_dan(img, x, y, u * 1.25, .72 * kep(s / .05) * kep(1 - (s - .30) / .45) * m)
        for i in range(7):          # khói kéo theo đường đạn
            k = i / 7; q = kep((d - T * k) / .60); 0 < q < 1 and khoi(img, ax + (x - ax) * k, ay + (y - ay) * k - u * .30 * math.sin(math.pi * k), u * (.20 + .34 * q), (176, 172, 168), .46 * (1 - q) * m, h + i, q)
        q = d / .26; 0 < q < 1 and (lua(img, ax, ay, u * (.55 + .5 * ra(q)), q, h, .95 * m), loe(img, ax, ay, u * 1.3, (255, 190, 100), .8 * (1 - q) * m))
    else:
        if s < 0: return
        loe(img, x, y, u * 2.3, (255, 220, 160), 1.0 * kep(1 - s / .16) * m, 1.5); q = s / .46
        if q < 1: lua(img, x, y - u * .10 * q, u * (.75 + 1.05 * ra(q)), q, h + 1, m); [lua(img, x + math.cos(a) * u * .62 * ra(q), y + math.sin(a) * u * .55 * ra(q) - u * .12 * q, u * (.35 + .45 * ra(q)), min(1, q * 1.15), h + 2 + i, .85 * m) for i, a in enumerate((.5, 2.4, 4.3))]
        q2 = kep((s - .14) / .58)
        if 0 < q2 < 1: [khoi(img, x + math.cos(a) * u * (.25 + .7 * ra(q2)), y + math.sin(a) * u * (.2 + .5 * ra(q2)) - u * .55 * q2, u * (.42 + .42 * q2), (92, 84, 80), .55 * (1 - q2) ** 1.2 * m, h + 9 + i, q2) for i, a in enumerate((0, 1.3, 2.5, 3.7, 5.0))]
        vong_song(img, x, y, u, s / .40, (255, 186, 104), .4, 2.0, .12, .9 * m); tia_lua(img, x, y, u, s, (255, 186, 92), h, 34, None, 1, 2.1, .62)


def _voi(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e); h = int(e["hat"])
    if lop == "duoi":
        if s < 0: return
        al = kep(s / .04) * kep(1 - (s - .40) / .35) * m; r = np.random.default_rng(h + 40); k = ra(kep(s / .16)); R = u * 1.9; toi_dan(img, x, y, u * 1.15, .55 * al); nut = []
        for i in range(13):
            a = i * 2 * np.pi / 13 + r.uniform(-.25, .25); px, py = x + math.cos(a) * u * .30, y + math.sin(a) * u * .30; n = int(r.integers(3, 6)); ps = [(px, py)]
            for _ in range(n): a += r.uniform(-.55, .55); b = u * r.uniform(.09, .25) * k; px, py = px + math.cos(a) * b, py + math.sin(a) * b; ps.append((px, py))
            nut.append(ps)
        def ve_nut(c, ox, oy, lech=0, mau_=(20, 17, 16), day=.040):
            for ps in nut:
                for j in range(len(ps) - 1): ve.net(c, (ps[j][0] - ox + lech, ps[j][1] - oy + lech), (ps[j + 1][0] - ox + lech, ps[j + 1][1] - oy + lech), mau_, max(1, u * day * (1 - j / len(ps) * .75)))
        hop = (x - R, y - R, x + R, y + R); ve.nen_net(img, hop, lambda c, ox, oy: ve_nut(c, ox, oy, u * .018, (236, 226, 204), .030), .40 * al); ve.nen_net(img, hop, ve_nut, .78 * al)
        q = s / .34
        if 0 < q < 1: R = u * (1.25 - .45 * muot(kep(q * 2.2))); ve.nen_net(img, (x - R * 1.5, y - R * 1.5, x + R * 1.5, y + R * 1.5), lambda c, ox, oy: [ve.vong(c, (x - ox, y - oy + R * .12), R * .78, (34, 29, 29), 0)] + [ve.vong(c, (x - ox + math.cos(a) * R * .80, y - oy + math.sin(a) * R * .74), R * .20, (34, 29, 29), 0) for a in (-2.35, -1.87, -1.27, -.79)], .62 * (1 - q) * m)          # bóng bàn chân voi giáng xuống
        vong_bui(img, x, y, u, s / .70, (198, 178, 144), h, 1.35, .62 * m, 13); vong_bui(img, x, y, u, (s - .10) / .60, (176, 156, 126), h + 20, .85, .45 * m, 9)
    else:
        vong_song(img, x, y, u, s / .45, (255, 224, 160), .35, 1.9, .13, .8 * m); vong_song(img, x, y, u, (s - .09) / .42, (255, 224, 160), .3, 1.4, .08, .55 * m); tia_lua(img, x, y, u, s, (226, 204, 160), h, 16, None, 1, 1.5, .5)


def _si(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e)
    if lop == "duoi": return toi_dan(img, x, y, u * .95, .34 * kep(s / .05) * kep(1 - s / .6) * m)
    nhat(img, x, y, u, 45, 1.20, .12, s / .36, (150, 236, 255), .13, m); nhat(img, x, y, u, -45, 1.20, -.12, (s - .167) / .36, (255, 226, 150), .13, m); tia_lua(img, x, y, u, s, (190, 240, 255), e["hat"], 12, 45, .6, 1.4); tia_lua(img, x, y, u, s - .167, (255, 226, 150), e["hat"] + 3, 14, -45, .6, 1.5); loe(img, x, y, u * 1.1, (210, 240, 255), .7 * kep(1 - abs(s - .17) / .10) * m)


def _tot(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e); r = math.radians(g); co, si = math.cos(r), math.sin(r)
    if lop == "duoi": return vong_bui(img, x, y, u, s / .5, (200, 182, 150), e["hat"], .75, .36 * m, 8)
    for lech, tre, w in ((0, 0, .085), (-.30, .05, .045), (.30, .05, .045)):          # một mũi chính, hai mũi phụ
        q = (s + .05 - tre) / .34
        if 0 < q < 1:
            d1, d0 = -1.15 + 2.15 * muot(kep(q / .38)), -1.15 + 2.15 * muot(kep((q - .30) / .70)); px, py = x - si * u * lech, y + co * u * lech
            def giao(c, ox, oy): f = lambda a, b: (px + co * u * a - si * u * b - ox, py + si * u * a + co * u * b - oy); ve.da_giac(c, [f(d0, 0), f(d0 + (d1 - d0) * .70, w * .55), f(d1 - .26, w * .55), f(d1 - .24, w * 1.9), f(d1, 0), f(d1 - .24, -w * 1.9), f(d1 - .26, -w * .55), f(d0 + (d1 - d0) * .70, -w * .55)], 255)
            d1 - d0 > .05 and sang(img, (x - u * 1.5, y - u * 1.5, x + u * 1.5, y + u * 1.5), giao, mau, (1 - q ** 3) * m * (1 if not lech else .7), u * .07)
    vong_song(img, x, y, u, s / .30, (255, 236, 190), .25, .85, .08, .8 * m); tia_lua(img, x, y, u, s, (255, 226, 160), e["hat"], 15, g, .7, 1.35)


def _vuong(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e)
    if lop == "duoi": toi_dan(img, x, y, u * 1.3, .45 * kep(s / .05) * kep(1 - s / .7) * m); vong_bui(img, x, y, u, s / .65, (206, 186, 140), e["hat"], 1.2, .45 * m); return
    nhat(img, x, y, u, 78, 1.75, .30, s / .50, (255, 206, 96), .24, m); loe(img, x, y, u * 2.0, (255, 214, 120), .85 * kep(1 - s / .28) * (s >= 0) * m); vong_song(img, x, y, u, s / .55, (255, 214, 120), .5, 2.1, .11, .9 * m); tia_lua(img, x, y, u, s, (255, 220, 130), e["hat"], 26, 78, 1.0, 1.9, .65)


def _hau(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e)
    if lop == "duoi": return toi_dan(img, x, y, u * 1.05, .38 * kep(s / .05) * kep(1 - s / .65) * m)
    nhat(img, x, y, u, g + 70, 1.35, .52, s / .42, (214, 150, 255), .17, m); nhat(img, x, y, u, g - 70, 1.35, .52, (s - .20) / .42, (255, 214, 130), .17, m); loe(img, x, y, u * 1.4, (236, 190, 255), .7 * kep(1 - abs(s - .03) / .12) * m); loe(img, x, y, u * 1.4, (255, 222, 150), .8 * kep(1 - abs(s - .22) / .12) * m); tia_lua(img, x, y, u, s, (232, 190, 255), e["hat"], 14, g + 70, .7, 1.6); tia_lua(img, x, y, u, s - .20, (255, 222, 150), e["hat"] + 5, 18, g - 70, .7, 1.7)


def _phuc(img, bc, e, t, s, lop, u, mau, m):
    (ax, ay), (x, y), g, L = _duong(bc, e); d = s + e["cham"] - e["t0"]; T = e["cham"] - e["t0"]
    if lop == "duoi":
        for i in range(6): k = i / 5; q = kep((d - T * k * .9) / .62); 0 < q < 1 and khoi(img, ax + (x - ax) * k, ay + (y - ay) * k, u * (.34 + .34 * q), (58, 50, 70), .55 * (1 - q) * m, int(e["hat"]) + i, q)
        toi_dan(img, x, y, u * 1.05, .42 * kep(s / .05) * kep(1 - s / .6) * m)
    else: nhat(img, x, y, u, g + 58, 1.15, .22, s / .38, (236, 240, 255), .13, m); tia_lua(img, x, y, u, s, (226, 232, 255), e["hat"], 14, g, .9, 1.3)


DON = {"N": _ma, "R": _xe, "C": _phao, "B": _voi, "A": _si, "P": _tot, "K": _vuong, "Q": _hau, "X": _phuc}


def ve_don(img, bc, e, t, lop, manh=1.0):
    if e["t0"] <= t < e["t1"]: DON[e["ten"][-1]](img, bc, e, t, t - e["cham"], lop, bc.u, tuple(e.get("mau", (255, 214, 130))), manh)
