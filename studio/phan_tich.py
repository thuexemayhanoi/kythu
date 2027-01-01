"""Phân tích engine thống nhất cho ba môn (Engine Analysis): ba mức, có cache JSON, ghi rõ engine nào, sâu tới đâu, tốn bao lâu.

Cờ vua: Stockfish 19. Cờ tướng: Fairy-Stockfish với mạng CC0. Cờ úp: jqe, engine cờ úp thật sự, chỉ được thấy bàn công khai.
Không có engine thì vẫn chạy được, nhưng không có thanh thế trận, không gắn nhãn hay dở."""
import hashlib
import json
import os
import subprocess
import time

import phan_tich as pp
from dau_truong import dong_co as dc

from . import CACHE, GOC, doc, ghi

MUC = {"preview": 20_000, "standard": 200_000, "deep": 1_500_000}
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
