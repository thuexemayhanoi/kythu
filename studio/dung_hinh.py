"""Dựng hình (Video Renderer). DungHinh.khung(t) vẽ trọn một khung chỉ từ timeline và thời điểm t, không nhớ khung trước.

Nhờ vậy video chia thành mảnh, mỗi mảnh một tiến trình, hỏng mảnh nào làm lại mảnh đó, không ghi ảnh trung gian ra đĩa."""
import hashlib
import json
import math
import multiprocessing as mp
import os
import subprocess
import time
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from dau_truong import co_up as U

from . import GOC, LoiStudio, cau_hinh, chien_thuat, chuyen_dong, hieu_ung, hud, may_quay, quan_ve, ve
from .ban_ve import BoCuc, nen_ban
from .chuyen_dong import NuocDi, giay, kep, muot
from .phan_tich import cua_thang
from .van import di_bien

GD = cau_hinh("giao-dien"); CHAT_LUONG = {"nhap": ("veryfast", 24), "chuan": ("fast", 18), "cao": ("slow", 15)}


class Pha:
    """Một đoạn thế liền mạch: ván chính, biến phân tích, hoặc xem lại."""
    def __init__(s, bc, p, van):
        s.t0, s.loai, s.van, s.tu_the = p["t0"], p["loai"], van, p["tu_the"]
        if s.loai == "bien": ds = di_bien(van, s.tu_the, p["bien"]); s.the = [van.the[s.tu_the]] + [t for _, t in ds]; ns = [n for n, _ in ds]
        else: k = len(p["nuoc"]); s.the = van.the[s.tu_the:s.tu_the + k + 1]; ns = van.nuoc[s.tu_the:s.tu_the + k]
        s.nuoc = [(n, NuocDi(bc, _doi(van, n, x, s.the[i], s.the[i + 1]))) for i, (n, x) in enumerate(zip(ns, p["nuoc"]))]


def _doi(van, n, x, t0, t1):
    o = n.tu[1] * 9 + n.tu[0]; return {"quan": n.quan.ma, "vai": U.VAI.get(o) if n.quan.ma == "X" else None, "bat": n.bat, "danh": None if x.get("nhip") == "tua" or not n.bat else n.quan.ma, "tu": n.tu, "den": n.den, "o_bat": n.o_bat, "co": set(t1), "t0": x["t0"], "t1": x["t1"], "tl0": x.get("tl0"), "tl1": x.get("tl1"), "loai": "lat" if n.lat else "phong", "xe": n.xe and (n.xe[0], n.xe[1], n.xe[2], t1[n.xe[2]])}


class DungHinh:
    def __init__(s, tl, vans, pts):
        s.tl, s.vans, s.pts = tl, vans, pts; s.bc = {}; s.nen, s.bang = {}, {}; s.manh = GD["phong_cach"][tl.get("phong_cach", "kiem-hiep")]["hieu_ung"]
        for v in vans:
            if v.mon not in s.bc: b = BoCuc(v.mon, tl["kho"]); s.bc[v.mon] = b; n = nen_ban(b); s.bang[v.mon] = hud.Bang(b, n, GD["nhan_vat"][v.mon]); s.nen[v.mon] = n
        s.pha = [Pha(s.bc[vans[p["van"]].mon], p, vans[p["van"]]) for p in tl["pha"]]; s.chinh = [i for i, p in enumerate(s.pha) if p.loai == "chinh"]; s.suong = _suong(tl["w"] if "w" in tl else 1920); s.mq = {m: may_quay.tinh(b, tl["may_quay"]) for m, b in s.bc.items()}
        s._lop = lru_cache(24)(s._lop_goc)

    # --- thế cờ tại một thời điểm ---
    def _dang(s, ip, t):
        """(số nước đã xong, nước đang đi hoặc None) trong pha ip."""
        k, d = 0, None
        for i, (n, m) in enumerate(s.pha[ip].nuoc):
            if t >= m.het: k = i + 1
            elif t >= m.t0: d = i; break
            else: break
        return k, d

    def _lop_goc(s, ip, k, bo): p = s.pha[ip]; return quan_ve.lop_quan(s.bc[p.van.mon], p.the[k], bo)
    def pha_tai(s, t): return max((i for i, p in enumerate(s.pha) if p.t0 <= t + 1e-6), default=0)

    def cong_khai(s, t):
        """Trạng thái ván chính mà khán giả đã thấy tại t: (pha chính, số nước đã xuất phát, nước đó đã chạm quân chưa, đã lộ mặt chưa)."""
        ip = max((i for i in s.chinh if s.pha[i].t0 <= t + 1e-6), default=s.chinh[0]); p = s.pha[ip]; j = sum(t >= m.t0 for _, m in p.nuoc); i = p.tu_the + j
        if not j: return p, i, True, True
        m = p.nuoc[j - 1][1]; return p, i, t >= (m.th or m.t1), t >= (m.lo or m.t1)

    # --- vẽ ---
    def khung(s, t):
        ip = s.pha_tai(t); p = s.pha[ip]; bc = s.bc[p.van.mon]; img = s.nen[p.van.mon].copy(); s._phu_suong(img, bc, t); k, d = s._dang(ip, t); tl = s.tl; dau = [x for x in tl["dau"] if x["t0"] <= t <= x["t1"]]; hu = [x for x in tl["hieu_ung"] if x["t0"] <= t < x["t1"]]
        if p.nuoc and (k or d is not None):          # dấu nước vừa đi: nước cũ mờ đi khi nước mới xuất phát
            if d is not None: n, m = p.nuoc[d]; moi = muot(kep((t - (m.t0 if bc.mon == "co-vua" else m.t1 - .06)) / .2)); d and chien_thuat.nuoc_vua_di(img, bc, *_ab(p.nuoc[d - 1][0]), 1 - kep((t - m.t0) / .15), t, p.loai != "bien"); chien_thuat.nuoc_vua_di(img, bc, *_ab(n), moi, t, p.loai != "bien")
            else: chien_thuat.nuoc_vua_di(img, bc, *_ab(p.nuoc[k - 1][0]), 1, t, p.loai != "bien")
        for x in dau: chien_thuat.ve_dau(img, bc, x, t, "duoi")
        for x in hu: hieu_ung.ve_hieu_ung(img, bc, x, t, "duoi", s.manh)
        bo = ()
        if d is not None: n = p.nuoc[d][0]; bo = tuple(q for q in (n.quan.so, n.bat and n.bat.so, n.xe and n.xe[0]) if q is not None)
        c, inv = s._lop(ip, k, bo); cu = (t - p.t0) / giay("chuyen-the")
        if ip and cu < 1 and s.pha[ip - 1].van.mon == p.van.mon:          # đổi thế: hai lớp quân hòa vào nhau, không nhảy cóc
            a = muot(kep(cu)); q = s.pha[ip - 1]; kq = min(len(q.the) - 1, sum(p.t0 >= m.t1 for _, m in q.nuoc)); c0, i0 = s._lop(ip - 1, kq, ()); c, inv = cv2.addWeighted(c, a, c0, 1 - a, 0), cv2.addWeighted(inv, a, i0, 1 - a, 0)
        x0, y0, x1, y1 = bc.hop(12); r = img[y0:y1, x0:x1]; cv2.add(cv2.multiply(r, inv, scale=1 / 255), c, dst=r)
        if d is not None: n, m = p.nuoc[d]; m.ve(img, t, n.quan, p.the[d + 1][n.den], n.bat)
        for x in hu: hieu_ung.ve_hieu_ung(img, bc, x, t, "tren", s.manh)
        for x in dau: chien_thuat.ve_dau(img, bc, x, t, "tren")
        if p.loai != "chinh": s._gia(img, bc, p, t)
        mq = may_quay.tai(s.mq[bc.mon], t, bc); img = may_quay.quay(img, bc, *mq); s._thanh(img, bc, t); s._hud(img, bc, p, t); s._the(img, bc, t)
        for a, b in ((t / tl["mo"], 1), ((tl["tong"] - t) / tl["dong"], 1)):
            if a < 1: cv2.convertScaleAbs(img, dst=img, alpha=muot(kep(a)))
        return img

    def _gia(s, img, bc, p, t):
        """Biến phân tích và đoạn xem lại: bàn ngả màu, viền nét đứt chạy, để không ai nhầm với ván thật."""
        x0, y0, x1, y1 = bc.x, bc.y, bc.x + bc.bw, bc.y + bc.bh; r = img[y0:y1, x0:x1]; sau = next((q.t0 for q in s.pha if q.t0 > p.t0), s.tl["tong"]); a = muot(kep((t - p.t0) / .3)) * muot(kep((sau - t) / .2)); mau = chien_thuat.MAU["bien"] if p.loai == "bien" else (255, 214, 130)
        if p.loai == "bien": xam = cv2.cvtColor(cv2.cvtColor(r, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); cv2.addWeighted(cv2.multiply(xam, np.full_like(xam, (150, 176, 186)), scale=1 / 170), .45 * a, r, 1 - .45 * a, 0, dst=r)
        b = 13; cx = [(x0 - b, y0 - b), (x1 + b, y0 - b), (x1 + b, y1 + b), (x0 - b, y1 + b)]; pha = (t * 60) % 44
        for i in range(4):
            u, v = cx[i], cx[(i + 1) % 4]; L = math.dist(u, v); e = pha - 44
            while e < L: g, h = max(e, 0), min(e + 26, L); h > g and ve.net(img, (u[0] + (v[0] - u[0]) * g / L, u[1] + (v[1] - u[1]) * g / L), (u[0] + (v[0] - u[0]) * h / L, u[1] + (v[1] - u[1]) * h / L), tuple(int(m * a) for m in mau), 5); e += 44

    def _tieu_de(s, p, t):
        if p.loai == "bien": return "Biến giả định", chien_thuat.MAU["bien"]
        if p.loai == "xem-lai": return "Xem lại", (255, 214, 130)
        return next((x["tieu_de"] for x in reversed(s.tl["hud"]) if x["t0"] <= t < x["t1"]), s.tl["tieu_de"]), hud.VANG

    def _hud(s, img, bc, p, t):
        q, i, da_bat, da_lat = s.cong_khai(t); van = q.van; b = s.bang[van.mon]; td, mau = s._tieu_de(p, t); dang = 1 - van.toi_luot(i); xong = i == len(van.nuoc) and da_bat; hiep = _ten_mon(van.mon) + ("" if van.loai == "the" else f" · Hiệp {max(1, (i + 1) // 2)}")
        for ben in (0, 1):
            j = next((j for j in range(i, 0, -1) if van.nuoc[j - 1].ben == ben), 0); n = van.nuoc[j - 1] if j else None; moi = j == i; bat = van.bat_duoc(i if da_bat else i - 1, ben)
            kq = {"1-0": 0, "0-1": 1}.get(van.kq); d = {"tieu_de": hiep if ben == 0 else td, "mau_tieu_de": hud.VANG if ben == 0 else tuple(mau), "phu": (van.giai or "") if ben == 0 else _giai_doan(van, i), "nguoi": van.ben[ben] if van.ben else "", "on": dang == ben if i else dang != ben, "luot": not xong and dang != ben and p.loai == "chinh", "nuoc": n.ten if n else "Chưa đi",
                 "ghi": hud.ghi_nuoc(van, n, da_bat or not moi, da_lat or not moi) if n else "", "bat": tuple((x.ma, x.ben) for x in bat)}
            if xong and kq == ben and not n.het: d["ghi"] = "Thắng"
            elif xong and kq is None and van.kq == "1/2-1/2": d["ghi"] = "Hòa"
            a, y, _, _ = b.o[ben]; m = b.ve(ben, tuple(sorted(d.items()))); ve.tron(img[y:y + m.shape[0], a:a + m.shape[1]], m)
        if not bc.ngang: m = b.dau_de(td, _phu_doc(van, i), tuple(mau)); ve.tron(img[:m.shape[0]], m)

    def _thanh(s, img, bc, t):
        """Thanh thế trận, chạy mềm tới giá trị mới sau khi nước đi xong."""
        q, i, _, _ = s.cong_khai(t); b, pt = s.bang[q.van.mon], s.pts[s.vans.index(q.van)]; w1, w0 = cua_thang(pt, i), cua_thang(pt, max(i - 1, 0))
        if w1 is not None and w0 is not None:
            mm = q.nuoc[i - q.tu_the - 1][1] if i > q.tu_the else None; k = 1 if mm is None else muot(kep((t - max(mm.t1, mm.tl1 or 0)) / .6)); b.thanh(img, float(np.clip(w0 + (w1 - w0) * k, .015, .985)))

    def _the(s, img, bc, t):
        """Thẻ mở và thẻ kết cho video dài."""
        for x in s.tl.get("the", []):
            if x["t0"] <= t < x["t1"]:
                a = muot(kep((t - x["t0"]) / .4)) * muot(kep((x["t1"] - t) / .4)); m = _the_chu(s.tl["w"], s.tl["h"], x["dong"][0], tuple(x["dong"][1:])); toi = cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(cv2.resize(img, (img.shape[1] // 4, img.shape[0] // 4), interpolation=cv2.INTER_AREA), (0, 0), 5), (img.shape[1], img.shape[0])), alpha=.34); cv2.addWeighted(toi, a, img, 1 - a, 0, dst=img); ve.tron(img, m, a)

    def _phu_suong(s, img, bc, t):
        col, inv = s.suong; k = GD["suong"]["ngang" if bc.ngang else "doc"]; hx0, hy0, hx1, hy1 = bc.x - 22, bc.y - 22, bc.x + bc.bw + 22, bc.y + bc.bh + 22; lech = int(t * 16) % (col.shape[1] // 2)
        for x0, y0, x1, y1 in ((0, 0, bc.w, hy0), (0, hy1, bc.w, bc.h), (0, hy0, hx0, hy1), (hx1, hy0, bc.w, hy1)):
            if x1 > x0 and y1 > y0: r = img[y0:y1, x0:x1]; g = (slice(y0, y1), slice(x0 + lech, x1 + lech)); cv2.addWeighted(cv2.add(cv2.multiply(r, inv[g], scale=1 / 255), col[g]), k * 3, r, 1 - k * 3, 0, dst=r)


def _ab(n): return n.tu, n.den
def _ten_mon(m): return {"co-vua": "Cờ vua", "co-tuong": "Cờ tướng", "co-up": "Cờ úp"}[m]
def _giai_doan(van, i):
    from .phan_tich import giai_doan
    return giai_doan(van, i).capitalize()
def _phu_doc(van, i): return _ten_mon(van.mon) + ("" if van.loai == "the" else f" · Hiệp {max(1, (i + 1) // 2)}") + (f" · {van.giai}" if van.giai else "")          # thế cuối ván không có số hiệp thật nên không ghi


@lru_cache(2)
def _suong(w):
    """Sương lặp vòng theo chiều ngang, trôi chậm."""
    h, r = 1920, np.random.default_rng(5); w = max(w, 1920); z = np.zeros((h // 8, w // 8), np.float32)
    for k, a in ((3, 1), (6, .6), (12, .3), (26, .15)): g = r.random((k + 1, k), np.float32); g = np.hstack([g, g[:, :1]]); z += a * cv2.resize(g, (w // 8 + 1, h // 8), interpolation=cv2.INTER_CUBIC)[:, :w // 8]
    z = np.clip((z - z.mean()) / z.std() * .5 + .35, 0, 1); z = cv2.resize(np.hstack([z, z]), (w * 2, h), interpolation=cv2.INTER_CUBIC); a = np.clip(z * .62, 0, 1); col = (a[..., None] * np.float32((168, 180, 196))).astype(np.uint8); return col, cv2.merge([(255 * (1 - a)).astype(np.uint8)] * 3)


@lru_cache(8)
def _the_chu(w, h, to, nho):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (w, h)); g = ImageDraw.Draw(im); z = 74 if w > h else 66; f = hud.kh.fit(g, to, lambda k: hud.TT(k / 2 * 1.0), z * 2, (w - 200) // 2); ve.chu(g, w // 2, h // 2 - 50, to, f, (*hud.VANG, 255), bong=4); g.line([w // 2 - 220, h // 2 + 44, w // 2 + 220, h // 2 + 44], fill=(170, 138, 84, 255), width=2)
    for i, t in enumerate(nho): ve.chu(g, w // 2, h // 2 + 86 + 48 * i, t, hud.B(17), (*hud.TRANG, 255), bong=2)
    return ve.nhan_alpha(im)


# --- xuất video ---
_D = None
def _mo(tl, vans, pts): global _D; os.nice(2); _D = DungHinh(tl, vans, pts)


def _manh(viec):
    a, b, fps, tep, cl = viec; t0 = time.time(); pre, crf = CHAT_LUONG[cl]; w, h = _D.tl["w"], _D.tl["h"]; tam = tep.with_suffix(".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", pre, "-crf", str(crf), "-threads", "2", "-g", str(fps * 2), "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(tam)], stdin=subprocess.PIPE)
    try:
        for k in range(a, b): p.stdin.write(_D.khung(k / fps).data)
        p.stdin.close()
    except BrokenPipeError: pass
    if p.wait(): raise LoiStudio("dựng hình", f"ffmpeg hỏng ở mảnh {tep.name}")
    tam.replace(tep); import resource; return b - a, time.time() - t0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


MA_VE = ("ve", "ban_ve", "quan_ve", "chuyen_dong", "may_quay", "chien_thuat", "hieu_ung", "don_danh", "hud", "dung_hinh", "van"); CH_VE = ("kho", "chuyen-dong", "giao-dien", "may-quay")


def dau_van_tay(tl, pts=None):
    """Dấu của hình: timeline, mã vẽ và cấu hình vẽ. Đổi một trong ba thì mảnh hình cũ và phiếu duyệt cũ hết hiệu lực. Mã viết lời, trộn âm, SEO không tính vì không đụng tới hình;
    đường dẫn tệp tiếng cũng bỏ ra để hai máy khác nhau dựng cùng timeline thì cùng dấu. pts: kèm cửa thắng từng nước khi dùng làm khóa cho mảnh hình, vì thanh thế trận vẽ theo đó."""
    goc = {**tl, "cau": [{k: v for k, v in c.items() if k not in ("tep", "tieng", "moc")} for c in tl["cau"]]}; h = hashlib.sha256(json.dumps(goc, sort_keys=True, ensure_ascii=False).encode())
    for f in [GOC / f"studio/{x}.py" for x in MA_VE] + [GOC / f"studio/cau-hinh/{x}.json" for x in CH_VE] + [GOC / "ban-co/ban.py", GOC / "ban-co/quan.py"]: h.update(f.read_bytes())
    if pts: h.update(json.dumps([[(x.get("p0"), x.get("p1")) for x in p["nuoc"]] for p in pts]).encode())
    return h.hexdigest()[:16]


def dung(tl, vans, pts, ra, chat_luong="chuan", tien_trinh=None, giay_manh=10, in_ra=print):
    """Dựng phần hình (chưa có tiếng) vào ra/hinh.mp4, trả số đo hiệu suất. Mảnh đã xong thì bỏ qua."""
    fps, tong = tl["fps"], tl["khung"]; n = giay_manh * fps; o = Path(ra) / "manh" / f"{dau_van_tay(tl, pts)}-{chat_luong}"; o.mkdir(parents=True, exist_ok=True); viec = [(a, min(a + n, tong), fps, o / f"{a // n:04d}.mp4", chat_luong) for a in range(0, tong, n)]; can = [v for v in viec if not v[3].exists()]; k = min(tien_trinh or os.cpu_count() or 1, len(can) or 1); t0 = time.time(); do = []
    if can:
        with mp.get_context("spawn").Pool(k, _mo, (tl, vans, pts)) as pool:
            for x in pool.imap_unordered(_manh, can): do.append(x); in_ra(f"  dựng {sum(d[0] for d in do)}/{sum(v[1] - v[0] for v in can)} khung, {sum(d[0] for d in do) / (time.time() - t0):.1f} khung/giây", flush=True)
    ds = o / "ds.txt"; ds.write_text("".join(f"file '{v[3].name}'\n" for v in viec)); hinh = Path(ra) / "hinh.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(ds), "-c", "copy", str(hinh)], check=True); g = time.time() - t0
    return {"khung": tong, "khung_dung_lai": sum(v[1] - v[0] for v in can), "giay_dung": round(g, 1), "khung_moi_giay": round(sum(d[0] for d in do) / g, 1) if do else None, "tien_trinh": k, "ram_mb_moi_tien_trinh": round(max((d[2] for d in do), default=0)), "manh": len(viec), "dung_lai_tu_cache": len(viec) - len(can)}

