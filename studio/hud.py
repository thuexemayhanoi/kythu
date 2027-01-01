"""Bảng thông tin quanh bàn. Ngang: hai bảng hai bên theo ảnh mẫu. Dọc: tên trận phía trên, mỗi bên một dải mỏng. Không có chữ nào nằm trên bàn cờ.

Chỉ hiện điều đã xảy ra và khán giả được thấy: quân lật ghi sau khi lật xong, quân bị bắt lúc còn úp vẫn vẽ úp."""
from functools import lru_cache

import ban
import cv2
import khung as kh
import numpy as np
import quan as qv
from PIL import Image, ImageDraw, ImageFilter

from . import cau_hinh, quan_ve, ve

GD = cau_hinh("giao-dien"); Z = 2; VANG, TRANG, MO = kh.GOLD, kh.WHT, (222, 206, 170)
TT, B, R = kh.TT, kh.B, kh.R_
TEN_QUAN = {"co-vua": dict(K="Vua", Q="Hậu", R="Xe", B="Tượng", N="Mã", P="Tốt"), "co-tuong": dict(K="Tướng", A="Sĩ", B="Tượng", N="Mã", R="Xe", C="Pháo", P="Tốt", X="quân úp")}
TEN_QUAN["co-up"] = TEN_QUAN["co-tuong"]


def ghi_nuoc(van, n, da_bat, da_lat):
    """Dòng chú dưới nước đi, chỉ gồm phần đã diễn ra trên bàn."""
    q = TEN_QUAN[van.mon]; ra = []
    if n.bat and da_bat: ra.append(f"Bắt {q[n.bat.ma]}")
    if n.lat and da_lat: ra.append(f"Lật ra {q[n.lat]}")
    if n.phong and da_lat: ra.append(f"Hóa thành {q[n.phong]}")
    if da_bat and n.het: ra = ["Chiếu hết" if van.mon == "co-vua" else "Chiếu bí"]
    elif da_bat and n.chieu and len(ra) < 2: ra.append("Chiếu Vua" if van.mon == "co-vua" else "Chiếu Tướng")
    s = ", ".join(ra); return s[:1].upper() + s[1:].replace(", Lật", ", lật").replace(", Chiếu", ", chiếu").replace(", Bắt", ", bắt")


class Bang:
    def __init__(s, bc, nen, nhan_vat):
        s.bc, s.nv = bc, nhan_vat; s.goc = Image.fromarray(nen); s.o = [tuple(b) for b in bc.k["bang"]] if bc.ngang else s._dai()
        for a, b, c, d in s.o:          # bóng của bảng in luôn vào phông, để máy quay phóng bàn thì bảng vẫn đứng yên
            m = np.zeros(nen.shape[:2], np.uint8); cv2.rectangle(m, (a, b + 6), (c, d + 6), 150, -1); m = cv2.GaussianBlur(m, (0, 0), 14); nen[:] = cv2.multiply(nen, cv2.merge([255 - m] * 3), scale=1 / 255)

    def _dai(s):
        bc = s.bc; y0, y1 = bc.y - 22 - 10, bc.y + bc.bh + 22 + 26; h = 88; a, b = bc.x - 22, bc.x + bc.bw + 22; return [(a, y1, b, y1 + h), (a, y0 - h, b, y0)]          # thứ tự: bên đi trước (dưới), bên đi sau (trên)

    @lru_cache(400)
    def ve(s, ben, khoa):
        """khoa: bộ giá trị chữ và quân cần hiện, cũng là khóa cache."""
        return (s._ngang if s.bc.ngang else s._doc)(ben, dict(khoa))

    def _nen(s, ben, on):
        a, b, c, d = s.o[ben]; w, h = (c - a) * Z, (d - b) * Z; nv = s.nv[ben]; im = s.goc.crop((a, b, c, d)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(8 * Z)); im = Image.blend(im, Image.new("RGB", (w, h), tuple(nv["nen"])), .80); g = ImageDraw.Draw(im); r = 18 * Z
        g.rounded_rectangle([0, 0, w - 1, h - 1], r, outline=(250, 210, 120) if on else (150, 122, 76), width=(4 if on else 2) * Z)
        if s.bc.ngang: g.rounded_rectangle([8 * Z, 8 * Z, w - 8 * Z, h - 8 * Z], 12 * Z, outline=(104, 86, 58), width=Z)
        return im, ban.rr(w, h, r)

    def _xong(s, im, m): im = im.convert("RGBA"); im.putalpha(m); return ve.nhan_alpha(im.resize((im.width // Z, im.height // Z), Image.LANCZOS))

    def _quan_bat(s, im, ds, x, y, r, buoc, hang):
        if s.bc.mon == "co-vua":          # quân đen không chìm vào bảng tối: lót một dải sáng
            c, h = min(len(ds), hang), (len(ds) - 1) // hang + 1; m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([(x - r * 1.35) * Z, (y - r * 1.25) * Z, (x + (c - 1) * buoc + r * 1.35) * Z, (y + (h - 1) * buoc + r * 1.25) * Z], 8 * Z, fill=150); im.paste((168, 172, 184), (0, 0), m)
        for i, (ma, ben) in enumerate(ds): p = quan_ve.bieu_tuong(s.bc.mon, ma, ben, r * Z); k = Image.fromarray(_bo_nhan(p), "RGBA"); im.paste(k, (int((x + (i % hang) * buoc) * Z - p.shape[1] / 2), int((y + (i // hang) * buoc) * Z - p.shape[0] / 2)), k)

    def _ngang(s, ben, d):
        im, m = s._nen(ben, d["on"]); w = im.width // Z; cx = w // 2; g = ImageDraw.Draw(im); nv = s.nv[ben]; T = lambda y, t, f, c: g.text((cx * Z, y * Z), t, font=f, fill=c, anchor="mm")
        T(56, d["tieu_de"], kh.fit(g, d["tieu_de"], TT, 44, w - 50), tuple(d.get("mau_tieu_de", VANG))); kh.div(g, cx, 102, w // 2 - 36); my = 300
        if d["phu"]: T(125, d["phu"], kh.fit(g, d["phu"], R, 21, w - 60), MO)
        q = Image.new("L", im.size, 0); ImageDraw.Draw(q).ellipse([(cx - 155) * Z, (my - 155) * Z, (cx + 155) * Z, (my + 155) * Z], fill=120); im.paste(tuple(nv["quang"]), (0, 0), q.filter(ImageFilter.GaussianBlur(26 * Z))); g = ImageDraw.Draw(im); k = .92
        for r, v in ((168 * k, 2), (158 * k, 1), (140 * k, 1)): g.ellipse([(cx - r) * Z, (my - r) * Z, (cx + r) * Z, (my + r) * Z], outline=VANG if v == 2 else (176, 150, 104), width=v * Z)
        for i in range(72):
            t = i * np.pi / 36; a, b = ((141, 157) if i % 6 == 0 else (150, 157)); g.line([(cx + a * k * np.cos(t)) * Z, (my + a * k * np.sin(t)) * Z, (cx + b * k * np.cos(t)) * Z, (my + b * k * np.sin(t)) * Z], fill=(200, 172, 116), width=Z)
        s._tuong(im, cx, my, 112 * k, ben); g = ImageDraw.Draw(im)
        T(506, nv["ten"], kh.fit(g, nv["ten"], TT, 72, w - 60), tuple(nv["mau"])); T(588, d["nguoi"] or nv["phe"], kh.fit(g, d["nguoi"] or nv["phe"], B, 29, w - 50), TRANG); T(626, (nv["phe"] if d["nguoi"] else "") + (" · " if d["nguoi"] and d["luot"] else "") + ("tới lượt" if d["luot"] else ""), R(23), VANG if d["luot"] else MO)
        kh.div(g, cx, 664, w // 2 - 36); T(706, "Nước vừa đi", B(25), VANG); T(760, d["nuoc"], kh.fit(g, d["nuoc"], B, 42, w - 50), TRANG)
        if d["ghi"]: T(814, d["ghi"], kh.fit(g, d["ghi"], R, 27, w - 40), MO)
        kh.div(g, cx, 862, w // 2 - 36); g.text((36 * Z, 905 * Z), "Đã bắt", font=B(25), fill=VANG, anchor="lm"); n = len(d["bat"])
        if not n: g.text((146 * Z, 905 * Z), "chưa có", font=R(27), fill=(190, 186, 176), anchor="lm")
        elif n <= 4: s._quan_bat(im, d["bat"], 170, 905, 27, 64, 4)
        else: g.text(((w - 36) * Z, 905 * Z), str(n), font=B(25), fill=TRANG, anchor="rm"); s._quan_bat(im, d["bat"], 54, 950, 18, 40.5, 9)
        return s._xong(im, m)

    def _tuong(s, im, x, y, r, ben):
        if s.bc.mon == "co-vua": n = int(250 * r / 112 * Z); p = qv.piece("K", not ben, n); im.paste(p, (int(x * Z - n / 2), int(y * Z - n / 2)), p)
        else: ban.disc(im, int(x * Z), int(y * Z), int(r * Z), ban.CREAM, quan_ve.DEN if ben else quan_ve.DO, ch=(ban.BLK if ben else ban.RED)["K"])

    def _doc(s, ben, d):
        im, m = s._nen(ben, d["on"]); w, h = im.width // Z, im.height // Z; nv = s.nv[ben]; s._tuong(im, 50, h / 2 - 2, 32, ben); g = ImageDraw.Draw(im); T = lambda x, y, t, f, c, neo: g.text((x * Z, y * Z), t, font=f, fill=c, anchor=neo)
        T(96, 27, nv["ten"], TT(40), tuple(nv["mau"]), "lm"); ten = (d["nguoi"] or nv["phe"]) + (" · tới lượt" if d["luot"] else ""); T(96, 69, ten, kh.fit(g, ten, R, 25, 296), VANG if d["luot"] else MO, "lm")
        n = len(d["bat"]); hang = 5 if n <= 5 else 6 if n <= 12 else 8; het = 402 + 31 * (hang - 1) + 14 if n > 5 else 0          # dãy quân đã bắt dừng ở đâu thì tên nước đi bắt đầu sau đó, không chồng chữ
        T(w - 24, 30, d["nuoc"], kh.fit(g, d["nuoc"], B, 32, min(330, w - 24 - het - 14)), TRANG, "rm")
        if d["ghi"]: T(w - 24, 67, d["ghi"], kh.fit(g, d["ghi"], R, 26, min(270, w - 24 - het - 14) if n > 6 else 270), MO, "rm")
        if n: s._quan_bat(im, d["bat"], 402 if n > 5 else 420, 26 if n > 5 else 44, 14 if n > 5 else 17, 31 if n > 5 else 37, hang)
        return s._xong(im, m)

    @lru_cache(60)
    def dau_de(s, tieu_de, phu, mau):
        """Tên trận cho khổ dọc, đặt trong vùng an toàn phía trên."""
        cx = (s.bc.an_toan[0] + s.bc.an_toan[2]) // 2; h = s.o[1][1] - 8; phu = _vua_dong(phu, 26, 760); im = Image.new("RGBA", (s.bc.w * Z, h * Z)); b = Image.new("L", im.size); g, gb = ImageDraw.Draw(im), ImageDraw.Draw(b); f = kh.fit(g, tieu_de, TT, 74, 820); y = h - 102
        for t, ff, yy in ((tieu_de, f, y), (phu, kh.fit(g, phu, B, 30, 760), h - 28)): gb.text((cx * Z, (yy + 3) * Z), t, font=ff, fill=230, anchor="mm")
        den = Image.new("RGBA", im.size, (0, 0, 0, 0)); den.putalpha(b.filter(ImageFilter.GaussianBlur(7 * Z))); im = Image.alpha_composite(im, den); g = ImageDraw.Draw(im); g.text((cx * Z, y * Z), tieu_de, font=f, fill=mau, anchor="mm"); g.text((cx * Z, (h - 28) * Z), phu, font=kh.fit(g, phu, B, 30, 760), fill=TRANG, anchor="mm")
        return ve.nhan_alpha(im.resize((s.bc.w, h), Image.LANCZOS))

    def thanh(s, img, p):
        """Thanh thế trận: phần của bên đi trước lớn dần khi bên đó hơn. Chỉ vẽ khi có engine chấm."""
        bc = s.bc; m0, m1 = tuple(s.nv[0]["mau"]), tuple(int(v * .42) for v in s.nv[1]["mau"])
        if bc.ngang: x = (bc.k["bang"][0][2] + bc.x - 22) // 2; a, b, c, d = x - 5, bc.y, x + 5, bc.y + bc.bh; g = int(d - (d - b) * p); o1, o0 = (a, b, c, g), (a, g, c, d)
        else: y = bc.y + bc.bh + 22 + 9; a, b, c, d = bc.x, y, bc.x + bc.bw, y + 9; g = int(a + (c - a) * p); o0, o1 = (a, b, g, d), (g, b, c, d)
        cv2.rectangle(img, (a - 2, b - 2), (c + 1, d + 1), (16, 14, 14), -1)
        for (x0, y0, x1, y1), mm in ((o0, m0), (o1, m1)):
            if x1 > x0 and y1 > y0: cv2.rectangle(img, (x0, y0), (x1 - 1, y1 - 1), mm, -1)
        if bc.ngang: cv2.line(img, (a - 2, (b + d) // 2), (c + 1, (b + d) // 2), (250, 210, 120), 1)
        else: cv2.line(img, ((a + c) // 2, b - 2), ((a + c) // 2, d + 1), (250, 210, 120), 1)


def _vua_dong(s, nho_nhat, rong):
    """Tên giải quá dài thì cắt ở ranh giới từ và thêm dấu ba chấm, để chữ không bé hơn cỡ đọc được trên điện thoại. Tên đầy đủ vẫn nằm trong seo.json."""
    g = ImageDraw.Draw(Image.new("L", (8, 8))); f = B(nho_nhat); w = s.split()
    if g.textlength(s, font=f) <= rong * Z: return s
    while w and g.textlength(" ".join(w) + "…", font=f) > rong * Z: w.pop()
    return " ".join(w).rstrip(" ,·") + "…"


def _bo_nhan(p): a = np.maximum(p[..., 3:].astype(np.float32), 1); return np.dstack([np.clip(p[..., :3].astype(np.float32) * 255 / a, 0, 255), p[..., 3:]]).astype(np.uint8)
