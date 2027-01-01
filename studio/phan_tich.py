"""Phân tích engine thống nhất cho ba môn (Engine Analysis): ba mức, có cache JSON, ghi rõ engine nào, sâu tới đâu, tốn bao lâu.

Cờ vua: Stockfish 19. Cờ tướng: hội đồng engine (dau_truong/hoi_dong.py), Fairy-Stockfish làm chủ lực; thiếu engine phụ thì chủ lực làm một mình. Cờ úp: jqe, engine cờ úp thật sự, chỉ được thấy bàn công khai.
Không có engine thì vẫn chạy được, nhưng không có thanh thế trận, không gắn nhãn hay dở."""
import gzip
import hashlib
import json
import os
import subprocess
import time

import phan_tich as pp
from dau_truong import dong_co as dc
from dau_truong import hoi_dong as hd
from dau_truong import may_tuong as mt

from . import CACHE, GOC, doc, ghi

MUC = {"preview": 20_000, "standard": 200_000, "deep": 1_500_000}
BA_BAC = {"preview": (20_000, 60_000, 150_000), "standard": (100_000, 400_000, 1_000_000), "deep": (375_000, 1_500_000, 4_500_000)}          # cờ tướng: thế thường, thế hệ trọng, thế các engine còn cãi nhau
KHO = dc.KHO
MAY = {"co-vua": KHO / "stockfish", "co-tuong": KHO / "fairy", "co-up": "jqe"}
TEN = {"co-vua": "Stockfish 19", "co-tuong": "Fairy-Stockfish", "co-up": "jqe"}


def co_may(mon): return MAY[mon] in dc.san_co() if mon == "co-up" else (MAY[mon].exists() and os.access(MAY[mon], os.X_OK))


def _phien_ban(mon):
    """Dòng 'id name' engine tự khai."""
    lenh = [dc._t(x) for x in dc.DS["jqe"]["lenh"]] if mon == "co-up" else [str(MAY[mon])]
    ra = subprocess.run(lenh, input="uci\nquit\n", capture_output=True, text=True, timeout=30, cwd=os.path.dirname(lenh[0]), env={**os.environ, **{k: dc._t(v) for k, v in dc.DS.get("jqe" if mon == "co-up" else "", {}).get("moi_truong", {}).items()}}).stdout
    return next((d[8:].strip() for d in ra.splitlines() if d.startswith("id name")), TEN[mon])


class _Ghi(dc.DongCo):
    """Engine có sổ ghi: độ sâu, số nút, thời gian, số nước tới chiếu hết của từng thế."""
    so = []

    def nghi(s, vi_tri, nut=None, ms=None):
        t = time.monotonic(); r = super().nghi(vi_tri, nut, ms); d = r["diem"]
        _Ghi.so.append({"sau": r["sau"], "nut": r["nut"], "ms": round(1000 * (time.monotonic() - t)), "het": None if d is None or abs(d) < 29000 else (30000 - abs(d)) * (1 if d > 0 else -1)}); return r


def phan_tich(van, muc="standard", lam_lai=False):
    """Trả dữ liệu phân tích của cả ván, lấy từ cache nếu cùng kỳ phổ, cùng engine, cùng mức."""
    if van.mon == "co-tuong" and not lam_lai and (d := _trong_kho(van, muc)): return d | {"giai": van.v.get("giai"), "ben": van.ben}
    if van.mon == "co-tuong" and mt.san_co(): return _hoi_dong(van, muc, lam_lai)
    nut = MUC[muc] if co_may(van.mon) else None; khoa = hashlib.sha256(json.dumps([van.mon, van.v["nuoc"], van.fen[0], nut, 4], ensure_ascii=False).encode()).hexdigest()[:16]; tep = CACHE / "phan-tich" / f"{van.id}-{khoa}.json"
    if tep.exists() and not lam_lai: return doc(tep) | {"giai": van.v.get("giai"), "ben": van.ben}          # tên trận lấy theo kỳ phổ hiện tại, không theo cache
    _Ghi.so = []; cu, pp.DongCo = pp.DongCo, _Ghi; t = time.monotonic()
    try: d = pp.phan_tich(van.v, str(MAY[van.mon]) if nut else None, nut or 0)
    finally: pp.DongCo = cu
    so = _Ghi.so; n = d["nuoc"]
    for i, x in enumerate(n):          # so[i] là thế trước nước i + 1
        if i < len(so): x["sau"], x["nut"], x["ms"] = so[i]["sau"], so[i]["nut"], so[i]["ms"]; x["het_trong"] = so[i]["het"]
    if nut: d["may"] = {"ten": TEN[van.mon], "phien_ban": _phien_ban(van.mon), "muc": muc, "nut_moi_the": nut, "luong": 1, "bo_nho_mb": 128, "so_the": len(so), "giay": round(time.monotonic() - t, 1), "sau_trung_binh": round(sum(s["sau"] or 0 for s in so) / max(1, len(so)), 1), "thay_quan_up": False}
    d["may_cham"] = f"{TEN[van.mon]}, {nut} nút mỗi thế" if nut else None; d["giai"] = van.v.get("giai"); ghi(tep, che(d)); return d


def _vi_tri(van):
    """Câu lệnh position của mọi thế trong ván, đúng như lúc phan_tich.py của skill đi lại kỳ phổ, kèm bên đang đi và luật đã xử xong ván chưa."""
    b = pp.ban_dau(van.v); xong = lambda: bool(b.ket_qua) and not getattr(b.v, "duoc_xin_hoa", False); ra = [(b.vi_tri(False), b.ben, xong())]
    for m in van.v["nuoc"]: b.di(m); ra.append((b.vi_tri(False), b.ben, xong()))
    return ra


KHO_PT = GOC / "ky-pho/co-tuong-phan-tich"          # kết quả mức deep của cả hội đồng, cất trong kho để máy nào cũng dựng phim được ngay


def _khoa(van, nut, co): return hashlib.sha256(json.dumps([van.mon, van.v["nuoc"], van.fen[0], nut, "hoi-dong", hd.PB, [[m, mt.DS[m]["commit"]] for m in co], mt.THANG], ensure_ascii=False).encode()).hexdigest()[:16]


def _trong_kho(van, muc):
    f = KHO_PT / f"{van.id}-{_khoa(van, BA_BAC[muc], mt.HOI_DONG)}.json.gz"; return json.loads(gzip.decompress(f.read_bytes())) if f.exists() else None


def _hoi_dong(van, muc, lam_lai=False):
    """Cờ tướng: cả hội đồng engine chấm mọi thế, chỗ bất đồng hay hệ trọng thì hỏi sâu thêm. Kỳ phổ giữ nguyên từng nước."""
    nut = BA_BAC[muc]; co = [m for m in mt.HOI_DONG if m in mt.san_co()] or mt.san_co()[:1]
    khoa = _khoa(van, nut, co); tep = CACHE / "phan-tich" / f"{van.id}-{khoa}.json"
    if tep.exists() and not lam_lai: return doc(tep) | {"giai": van.v.get("giai"), "ben": van.ben}
    t = time.monotonic(); vts = _vi_tri(van)
    with hd.HoiDong(co) as h:
        gop = h.doc_van(vts, nut, van.v["nuoc"]); ten = ", ".join(mt.DS[m]["ten"] for m in h.ma); d = pp.phan_tich(van.v, ten, nut[0], e=h); n = d["nuoc"]
        for i, x in enumerate(n):
            g = gop[i]; x |= {"sau": g["sau"], "nut": g["nut"], "dong_thuan": g["dong_thuan"], "vong": g["bac"], "y_kien": {m: {"nuoc": y["nuoc"], "ten": _ten(van, i, y["nuoc"]), "cua": y["wr"]} for m, y in g["y"].items()}, "khac": [{"m": k["nuoc"], "ten": _ten(van, i, k["nuoc"]), "cua": k["wr"]} for k in g["khac"] if k["nuoc"]]} | ({"doi_chung": g["doi_chung"]} if "doi_chung" in g else {})          # mọi số "cua" là cửa thắng của bên đang đi
            if g["sat"] is not None: x["het_trong"] = (30000 - abs(g["sat"])) * (1 if g["sat"] > 0 else -1)
        _dieu_thu(n, h, vts, nut[1]); may = {m: h.may[m].ten if m in h.may else mt.DS[m]["ten"] for m in h.ma}; tk = h.tk
    d["may"] = {"ten": "Hội đồng engine: " + ten if len(may) > 1 else ten, "phien_ban": " + ".join(may.values()), "muc": muc, "nut_moi_the": nut[0], "nut_he_trong": nut[1], "nut_bat_dong": nut[2], "luong": 1, "bo_nho_mb": 64, "so_the": len(vts), "giay": round(time.monotonic() - t, 1), "sau_trung_binh": round(sum(g["sau"] for g in gop.values()) / len(gop), 1), "thay_quan_up": False, "hoi_dong": list(may), "tong_ket": tk}
    d["may_cham"] = f"{ten}, {nut[0]} tới {nut[2]} nút mỗi thế"; d["giai"] = van.v.get("giai"); d["moc"] = moc(d); ghi(tep, d); return d


def _ten(van, i, m):
    """Tên tiếng Việt của một nước ở thế i, kể cả nước không đi trong ván."""
    b = ["."] * 90
    for (c, h), q in van.the[i].items(): b[c + 9 * h] = q.ma.upper() if q.ben == 0 else q.ma.lower()
    a = mt.doi_hang(m, -1); return pp.ten_xq(b, a)


def _dieu_thu(n, h, vts, nut):
    """Nước duy nhất giữ được thế: mọi engine cùng chọn nó, và phương án thứ hai kém từ 15 điểm phần trăm. Không phải nước bắt hay chiếu hiển nhiên, hoặc là thí quân, thì gọi là diệu thủ."""
    for i, x in enumerate(n):
        if x.get("tot") != x["m"] or x["so_cach"] < 3 or x.get("p1") is None or x["p1"] < .4 or x["dong_thuan"] not in ("nhất trí", "gần nhau", "một engine"): continue
        if not (x["vong"] > 1 or {"thi", "bay", "phan", "ngoat"} & set(x["nhan"]) or i and "sai" in n[i - 1]["nhan"]): continue
        v = h._vong([(i, vts[i][0], nut, 2, None)]); cach = []
        for m in h.ma:
            c = v[m][i]["cac"]; th = mt.THANG.get(m, {}); cach.append(hd.cua(c[0], th) - hd.cua(c[1], th) if len(c) > 1 and c[0]["nuoc"] == x["m"] else 0)
        if cach and min(cach) >= .08 and sum(cach) / len(cach) >= .15: x["duy_nhat"] = round(sum(cach) / len(cach), 3); x["dieu_thu"] = "thi" in x["nhan"] or not x.get("bat") and not x["chieu"] and not x["dang_bi_chieu"]


def moc(d):
    """Các thời điểm đáng kể, lấy thẳng từ số liệu: để người viết lời chọn chuyện. Không có câu văn nào ở đây."""
    n, ra = d["nuoc"], []; them = lambda x, loai, **k: ra.append({"luot": x["stt"], "ben": x["ben"], "nuoc": x["ten"], "loai": loai, "truoc": round(x["p0"], 2), "sau": round(x["p1"], 2), "nen_di": x.get("ten_tot") if x.get("tot") != x["m"] else None, "dong_thuan": x.get("dong_thuan"), **k})
    for i, x in enumerate(n):
        if x.get("p0") is None or x.get("p1") is None: continue
        t = x["nhan"]; ht, sau = x.get("het_trong"), n[i + 1].get("het_trong") if i + 1 < len(n) else None
        if "sai" in t: them(x, "sai lầm lớn" if x["p0"] - x["p1"] >= .3 else "sai lầm", bi=x.get("ten_dap"))
        if "thi" in t: them(x, "thí quân", bo=x.get("mat"))
        if x.get("dieu_thu"): them(x, "diệu thủ", hon_nuoc_hai=x["duy_nhat"])
        elif x.get("duy_nhat"): them(x, "nước duy nhất", hon_nuoc_hai=x["duy_nhat"])
        if "bay" in t: them(x, "bẫy sập", moi=x.get("moi"))
        if "phan" in t: them(x, "phản đòn")
        if "ngoat" in t: them(x, "đảo chiều hẳn")
        if ht and ht > 0 and not (sau and sau < 0) and not x["het"]: them(x, "bỏ lỡ sát cục", so_nuoc=(ht + 1) // 2)
        if sau and sau < 0 and not (ht and ht > 0) and not x["het"]: them(x, "bắt đầu sát cục", so_nuoc=(-sau + 1) // 2)
    return ra


def che(d):
    """Cờ úp: quân bị bắt lúc còn úp thì chỉ bên bắt biết nó là gì. Xóa danh tính đó khỏi mọi trường trước khi lời bình, hình và SEO đọc tới."""
    if d["mon"] != "co-up": return d
    n = d["nuoc"]
    for i, x in enumerate(n):
        if x.get("bat_up"): x["bat"], x["ma_bat"] = "quân úp", "X"
        sau = n[i + 1] if i + 1 < len(n) else {}
        if sau.get("bat_up"):
            for k in ("mat", "b2"):
                if k in x: x[k] = "quân úp"
    return d


def cua_thang(pt, i):
    """Cửa thắng của bên đi trước sau nước i, None nếu không có engine."""
    n = pt["nuoc"]; return (n[0].get("wr0") if i == 0 else n[i - 1].get("wr1")) if n and pt.get("may") else None


def giai_doan(van, i):
    """Khai cuộc, trung cuộc, tàn cuộc, theo số nước và số quân còn lại."""
    con = sum(q.ma not in "KP" for q in van.the[i].values()); dau = sum(q.ma not in "KP" for q in van.the[0].values())
    return "tàn cuộc" if con <= dau * .45 else "khai cuộc" if i <= 20 and con >= dau - 2 else "trung cuộc"


def vat_chat(van, i):
    """Chênh lệch quân (bên đi trước trừ bên đi sau) theo thang điểm của từng môn. Quân úp tính theo giá trung bình."""
    g = pp.GIA[van.mon]; return round(sum((1 if q.ben == 0 else -1) * g.get(q.ma, 0) for q in van.the[i].values() if q.ma != "K"), 1)
