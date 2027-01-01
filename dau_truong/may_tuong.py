"""Engine cờ tướng, chung một cửa cho UCI và UCCI. Lõi chỉ biết một cách viết nước (hàng 1 tới 10 như Fairy-Stockfish); engine nào đếm hàng từ 0 thì đổi ở đây, hai chiều.

Danh sách, giấy phép, commit: engine/co-tuong/engines.json. Cài: python3 engine/co-tuong/cai.py"""
import json
import os
import re
import time

from .dong_co import GOC, KHO, DongCo, LoiEngine

_d = json.loads((GOC / "engine/co-tuong/engines.json").read_text("utf-8")); DS, HOI_DONG = _d["engine"], _d["hoi_dong"]
_th = GOC / "engine/co-tuong/thang.json"; THANG = json.loads(_th.read_text("utf-8")) if _th.exists() else {}
_t = lambda s: str(s).replace("{k}", str(KHO / "co-tuong")).replace("{c}", str(KHO)).replace("{kho}", str(GOC))
doi_hang = lambda s, d: re.sub(r"\b([a-i])(\d+)([a-i])(\d+)\b", lambda t: f"{t[1]}{int(t[2]) + d}{t[3]}{int(t[4]) + d}", s)
HET = 30000


def tep_chay(ma): return _t(DS[ma]["lenh"][-1])
def san_co(): return [m for m in DS if os.path.exists(tep_chay(m)) and ("cai_bang" in DS[m] or (KHO / "co-tuong" / m / ".xong").exists())]


class MayTuong(DongCo):
    def __init__(s, ma, luong=1, bo_nho=64):
        if ma not in DS: raise LoiEngine(f"không có engine cờ tướng {ma!r}")
        s.c = c = DS[ma]; s.ma, s.dem, s.chi_ms, s.thang = ma, False, c.get("chi_ms", False), 400; s.ucci = c["giao_thuc"] == "ucci"; s.hang = c["hang"]
        s.lenh = [_t(x) for x in c["lenh"]]; s.dat = {**({"hashsize": max(16, bo_nho)} if s.ucci else {"Threads": luong, "Hash": bo_nho}), **{k: _t(v) for k, v in c["tuy_chon"].items()}}; s.mt = dict(os.environ); s.p = None; s.nhieu = 1; s.ten = c["ten"]; s.mo()

    def _mo_tien_trinh(s):
        import queue
        import subprocess
        import threading
        from pathlib import Path
        s.dong(); s.q = queue.Queue()
        s.p = subprocess.Popen(s.lenh, cwd=Path(s.lenh[-1]).parent, env=s.mt, stdin=-1, stdout=-1, stderr=subprocess.DEVNULL, text=True, bufsize=1, errors="replace")
        threading.Thread(target=lambda p, q: ([q.put(x.rstrip("\n")) for x in p.stdout], q.put(None)), args=(s.p, s.q), daemon=True).start()

    def mo(s):
        s._mo_tien_trinh(); s.gui("ucci" if s.ucci else "uci"); ra = s.cho("ucciok" if s.ucci else "uciok", 60); s.ten = next((x[8:].strip() for x in ra if x.startswith("id name ")), s.ten)
        if v := next((x[11:].strip() for x in ra if x.startswith("id version ")), None): s.ten += f" {v}"
        for k, v in s.dat.items(): s.gui(f"setoption {k} {v}" if s.ucci else f"setoption name {k} value {v}")
        s.nhieu = 1; s.gui("isready")
        if any("ERROR" in d for d in s.cho("readyok", 60)): raise LoiEngine(f"{s.ma}: không nạp được mạng")

    def moi(s):
        """Quên bảng nhớ, để cùng một thế và cùng số nút luôn ra cùng một câu trả lời dù hỏi theo thứ tự nào."""
        if s.ucci: s.gui("setoption newgame"); return
        s.gui("ucinewgame"); s.gui("isready"); s.cho("readyok", 60)

    def nghi(s, vi_tri, nut=None, ms=None, dong=1, chi=None):
        """Như DongCo.nghi, thêm 'cac': các phương án (MultiPV). chi: chỉ xét những nước này. UCCI không có hai thứ ấy thì trả một phương án."""
        d0 = s.hang - 1
        if s.chi_ms and not ms: ms = max(200, (nut or 10000) // 100)
        if not s.ucci and s.nhieu != dong and not s.chi_ms: s.gui(f"setoption name MultiPV value {dong}"); s.nhieu = dong
        s.gui(doi_hang(vi_tri, d0) if d0 else vi_tri); s.gui(("go time " if s.ucci else "go movetime ") + str(ms) if ms else f"go nodes {nut}" + (" searchmoves " + " ".join(doi_hang(x, d0) for x in chi) if chi and not s.ucci else ""))
        d = s._cho_nuoc(120 + (ms or 0) / 1000); w = d[-1].split(); cac = {}; tong = None
        r = {"nuoc": doi_hang(w[1], -d0) if w[0] == "bestmove" and len(w) > 1 else "(none)", "diem": None, "sau": None, "nut": None, "bien": [], "wdl": None, "cac": []}
        for x in d:
            w = x.split()
            if w[:1] != ["info"] or "string" in w[:2]: continue
            if "nodes" in w: tong = int(w[w.index("nodes") + 1])
            if "score" not in w or "pv" not in w: continue
            i = w.index("score"); cap = w[i + 1] in ("cp", "mate"); n = int(w[i + 2] if cap else w[i + 1]); so = int(w[w.index("multipv") + 1]) if "multipv" in w else 1
            if {"upperbound", "lowerbound"} & set(w) and so in cac: continue
            diem = n if not cap and abs(n) < 9800 or w[i + 1] == "cp" else (HET - (abs(n) if cap else 10000 - abs(n))) * (1 if n > 0 else -1)
            bien = [doi_hang(y, -d0) for y in w[w.index("pv") + 1:] if re.fullmatch(r"[a-i]\d+[a-i]\d+", y)]
            cac[so] = {"nuoc": bien[0] if bien else None, "diem": diem, "sau": int(w[w.index("depth") + 1]) if "depth" in w else None, "bien": bien, "wdl": [int(y) for y in w[w.index("wdl") + 1:w.index("wdl") + 4]] if "wdl" in w else None}
        if cac: r["cac"] = list({y["nuoc"]: y for k in sorted(cac, reverse=True) for y in [cac[k]]}.values())[::-1]; c = next((y for y in r["cac"] if y["nuoc"] == r["nuoc"]), r["cac"][0]); r |= {k: c[k] for k in ("diem", "sau", "bien", "wdl")}
        r["nut"] = tong; return r

    def _cho_nuoc(s, han):
        import queue
        ra, het = [], time.monotonic() + han
        while True:
            try: x = s.q.get(timeout=max(.01, het - time.monotonic()))
            except queue.Empty: raise LoiEngine(f"{s.ma}: quá {han:.0f} giây không trả lời") from None
            if x is None: raise LoiEngine(f"{s.ma}: engine dừng giữa chừng, dòng cuối {ra[-2:]}")
            ra.append(x)
            if x.startswith(("bestmove", "nobestmove")): return ra
