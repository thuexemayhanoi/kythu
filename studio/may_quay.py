"""Đạo diễn máy quay 2D (Camera Director): phóng quanh một điểm đứng yên trên bàn. Không xoay, không nghiêng, không lắc.

Khung bàn, bảng thông tin và phông đứng yên; chỉ lòng bàn phóng, như nhìn qua ô cửa. Nhờ vậy bàn không trôi xuống dưới bảng tên.

Mốc máy quay: {"t", "giay", "o": [ô phải giữ trong khung, ô đầu là điểm nhắm], "ti_le"}. ti_le 1 là toàn cảnh.
Tỉ lệ tự hạ xuống nếu phóng nữa thì một ô cần giữ sẽ lọt ra ngoài vùng nhìn thấy."""
from functools import lru_cache

import cv2
import numpy as np

from . import cau_hinh
from .chuyen_dong import kep, muot

MQ = cau_hinh("may-quay")


def vung_nhin(bc): return bc.x, bc.y, bc.x + bc.bw, bc.y + bc.bh


def tinh(bc, moc):
    """Đổi mốc thành (t0, t1, x, y, tỉ lệ) đã kẹp an toàn."""
    ra = []; vx0, vy0, vx1, vy1 = vung_nhin(bc)
    for m in sorted(moc, key=lambda m: m["t"]):
        if m.get("ti_le", 1) <= 1 or not m.get("o"): ra.append((m["t"], m["t"] + m.get("giay", MQ["ve_toan_canh"]), None, None, 1.0)); continue
        ps = [bc.tam(o) for o in m["o"]]; fx, fy = ps[0]; s = min(m["ti_le"], MQ["toi_da"]["ngang" if bc.ngang else "doc"]); le = bc.u * .50
        for x, y in ps:          # mỗi ô cần giữ cho một trần tỉ lệ
            for p, f, a, b in ((x, fx, vx0, vx1), (y, fy, vy0, vy1)):
                if p + le > f: s = min(s, max(1, (b - f) / (p + le - f)))
                if p - le < f: s = min(s, max(1, (f - a) / (f - p + le)))
        ra.append((m["t"], m["t"] + m.get("giay", MQ["vao"]), fx, fy, s))
    return ra


def tai(cac, t, bc):
    """(x, y, tỉ lệ) tại thời điểm t."""
    x, y, s = bc.x + bc.bw / 2, bc.y + bc.bh / 2, 1.0
    for t0, t1, fx, fy, k in cac:
        if t < t0: break
        p = muot(kep((t - t0) / max(t1 - t0, 1e-3)))
        if fx is not None:
            if s <= 1.0005: x, y = fx, fy                                # đang toàn cảnh thì đổi tâm không ai thấy
            else: x, y = x + (fx - x) * p, y + (fy - y) * p
        s = s + (k - s) * p
    return x, y, s


@lru_cache(8)
def _goc_bo(w, h, r):
    """Mặt nạ lòng bàn bo góc, để phóng xong góc bàn vẫn tròn theo khung."""
    m = np.zeros((h * 2, w * 2), np.uint8); r *= 2; cv2.rectangle(m, (r, 0), (w * 2 - r, h * 2), 255, -1); cv2.rectangle(m, (0, r), (w * 2, h * 2 - r), 255, -1)
    for a in (r, w * 2 - r - 1):
        for b in (r, h * 2 - r - 1): cv2.circle(m, (a, b), r, 255, -1)
    return cv2.merge([cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)] * 3)


def quay(img, bc, x, y, s):
    """Phóng lòng bàn s lần quanh (x, y), ghi thẳng vào ảnh."""
    if s <= 1.0005: return img
    r = img[bc.y:bc.y + bc.bh, bc.x:bc.x + bc.bw]; m = _goc_bo(bc.bw, bc.bh, 14); p = cv2.warpAffine(r, np.float32([[s, 0, (1 - s) * (x - bc.x)], [0, s, (1 - s) * (y - bc.y)]]), (bc.bw, bc.bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); cv2.add(cv2.multiply(r, 255 - m, scale=1 / 255), cv2.multiply(p, m, scale=1 / 255), dst=r); return img


def nguoc(img, bc, x, y, s):
    """Trả lòng bàn về cỡ thường, để QA đọc thế cờ."""
    if s <= 1.0005: return img
    img = img.copy(); r = img[bc.y:bc.y + bc.bh, bc.x:bc.x + bc.bw]; r[:] = cv2.warpAffine(r.copy(), np.float32([[1 / s, 0, (1 - 1 / s) * (x - bc.x)], [0, 1 / s, (1 - 1 / s) * (y - bc.y)]]), (bc.bw, bc.bh), flags=cv2.INTER_LINEAR); return img
