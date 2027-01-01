"""Chuyển động quân cờ (Move Animation). Mọi hàm chỉ phụ thuộc thời điểm t, nên dựng lại khung nào cũng ra đúng khung đó, chia mảnh song song được."""
import math

from . import cau_hinh, don_danh, quan_ve

CD = cau_hinh("chuyen-dong")
giay = lambda k: CD[k]["dung"] / 1000
kep = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
muot = lambda x: x * x * x * (x * (6 * x - 15) + 10)                  # tăng giảm tốc êm ở hai đầu
ra = lambda x: 1 - (1 - x) ** 3
di = lambda x: .55 * muot(x) + .45 * (1 - (1 - x) ** 2.2) * muot(kep(x * 2.5))          # bật đi dứt khoát, hạ xuống từ tốn


def nhay(mon, n):
    """Quân nào phải nhấc cao: Mã đi chéo, Pháo nhảy ngòi khi ăn. Các quân khác trượt sát bàn."""
    return n["quan"] == "N" or mon != "co-vua" and n["quan"] == "C" and n["bat"] is not None or n.get("vai") == "N"


class NuocDi:
    """Một nước đi trên trục thời gian: t0 xuất phát, t1 đặt xuống, tl0 tới tl1 lật quân (cờ úp) hoặc hóa quân (phong cấp)."""

    def __init__(s, bc, n):
        s.bc, s.n = bc, n; s.a, s.b = bc.tam(n["tu"]), bc.tam(n["den"]); s.t0, s.t1 = n["t0"], n["t1"]; s.xa = math.dist(s.a, s.b); s.cao = 1.0 if nhay(bc.mon, n) else .38; s.tl0, s.tl1 = n.get("tl0"), n.get("tl1")
        s.th = s.t0 + (s.t1 - s.t0) * s._cham() if n["bat"] is not None else None; s.het = max(s.t1 + .14, (s.th or 0) + giay("bi-loai") if s.th else 0, s.tl1 or 0); s.van = s._huong_van(n.get("co", ())) if n["bat"] is not None else (0, 0)

    def _huong_van(s, co):
        """Hướng quân bị ăn văng ra: ưu tiên hướng ra đòn, nhưng nếu ô kế bên đang có quân thì lệch dần sang hướng trống để không đè lên quân nào."""
        d = max(s.xa, 1); hx, hy = (s.b[0] - s.a[0]) / d, (s.b[1] - s.a[1]) / d; c, h = s.n["o_bat"] or s.n["den"]
        for do in (0, 45, -45, 90, -90, 135, -135):
            g = math.radians(do); x, y = hx * math.cos(g) - hy * math.sin(g), hx * math.sin(g) + hy * math.cos(g); o = (c + round(x), h - round(y))
            if o not in co and o != s.n["den"]: return x, y
        return hx, hy

    def _cham(s):
        """Phần thời gian lúc hai quân chạm nhau: quân nhảy thì chạm khi hạ xuống, quân trượt thì chạm mép trước."""
        if s.cao >= 1 or s.n["o_bat"] != s.n["den"]: return .93
        can = 1 - .62 * s.bc.u / max(s.xa, 1); return next((k / 100 for k in range(100) if di(k / 100) >= can), 1.0)

    def ve(s, img, t, q0, q1, q_bat):
        """q0 mặt lúc đi, q1 mặt sau khi lật hoặc phong, q_bat quân bị ăn."""
        n, bc = s.n, s.bc; p = kep((t - s.t0) / (s.t1 - s.t0)); f = di(p); x, y = s.a[0] + (s.b[0] - s.a[0]) * f, s.a[1] + (s.b[1] - s.a[1]) * f
        if q_bat is not None:
            ox, oy = bc.tam(n["o_bat"]); k = kep((t - s.th) / giay("bi-loai"))
            if 0 < k < 1 and n.get("danh"): don_danh.ve_vo(img, bc, q_bat, ox, oy, k, s.van, n["danh"], math.degrees(math.atan2(s.b[1] - s.a[1], s.b[0] - s.a[0])) + 64)          # vỡ đúng theo đòn của quân đánh
            elif k < 1:          # bị đánh bật theo hướng ra đòn, xoay nhẹ, mờ dần; trước lúc chạm vẫn đứng nguyên
                e = ra(k); hx, hy = s.van; quan_ve.ve_quan(img, bc, q_bat, ox + hx * bc.u * .55 * e, oy + hy * bc.u * .55 * e - bc.u * .18 * math.sin(math.pi * k), 1 - .30 * e, .5 * k, 1 - k ** 1.6, 1.0, 26 * e * (1 if hx >= 0 else -1))
        if n.get("xe"):
            so, a, b, qx = n["xe"]; f2 = di(kep((t - s.t0 - .10) / (s.t1 - s.t0 - .10))); a, b = bc.tam(a), bc.tam(b); quan_ve.ve_quan(img, bc, qx, a[0] + (b[0] - a[0]) * f2, a[1] + (b[1] - a[1]) * f2, 1, .9 * math.sin(math.pi * f2))
        h = math.sin(math.pi * kep(p)) ** .8 * s.cao if 0 < p < 1 else 0; k = kep((t - s.t1) / .14); sc = 1 + (.15 if s.cao >= 1 else .07) * h - .035 * math.sin(math.pi * k) * (0 < k < 1); mat, sx = q0, 1.0
        if s.tl0 is not None:
            r = kep((t - s.tl0) / (s.tl1 - s.tl0))
            if n["loai"] == "lat":          # úp thành ngửa: bóp ngang về 0 đúng giữa nhịp rồi mở ra mặt mới
                w = abs(math.cos(math.pi * muot(r))); sx = max(.05, w); h = max(h, .8 * math.sin(math.pi * r)); sc = 1 + .12 * math.sin(math.pi * r)
            else: sc *= 1 + .22 * math.sin(math.pi * r)
            if r >= .5: mat = q1
        quan_ve.ve_quan(img, bc, mat, x, y, sc, h, 1.0, sx)

    @property
    def lo(s): return None if s.tl0 is None else (s.tl0 + s.tl1) / 2          # thời điểm danh tính hiện ra
