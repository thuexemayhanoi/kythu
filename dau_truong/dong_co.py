"""Chạy engine UCI như một tiến trình riêng. Engine chỉ nhận chuỗi do trọng tài viết ra, không có đường nào khác tới danh tính quân úp."""
import json
import math
import os
import queue
import subprocess
import threading
import time
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
KHO = Path(os.environ.get("KHO_ENGINE", GOC / ".cache/engine"))
_ds = GOC / "engine/co-up/engines.json"; DS = json.loads(_ds.read_text("utf-8"))["engine"] if _ds.exists() else {}
_th = GOC / "engine/co-up/thang.json"; THANG = json.loads(_th.read_text("utf-8")) if _th.exists() else {}      # thang đổi điểm sang xác suất, khớp từ giải đấu
_t = lambda s: str(s).replace("{k}", str(KHO / "co-up")).replace("{kho}", str(GOC))


class LoiEngine(RuntimeError):
    """Engine chết, treo hoặc trả lời hỏng."""


def san_co():
    """Các engine cờ úp đã cài xong trên máy này."""
    return [m for m in DS if (KHO / "co-up" / m / ".xong").exists()]


def xac_suat_thang(diem, thang=400):
    """Đổi điểm phần trăm Tốt của bên đang đi thành xác suất được điểm (thắng 1, hòa 0,5)."""
    if abs(diem) >= 29000: return 1.0 if diem > 0 else 0.0
    return 1 / (1 + math.exp(-diem / thang))


class DongCo:
    def __init__(self, ma, luong=1, bo_nho=32, lenh=None, tuy_chon=None):
        c = DS.get(ma, {}); self.ma, self.dem, self.chi_ms, self.thang = ma, c.get("dem", False), c.get("chi_ms", False), THANG.get(ma, 400)
        self.lenh = [_t(x) for x in (lenh or c["lenh"])]; self.dat = {"Threads": luong, "Hash": bo_nho, **{k: _t(v) for k, v in (tuy_chon or c.get("tuy_chon", {})).items()}}
        self.mt = {**os.environ, **{k: _t(v) for k, v in c.get("moi_truong", {}).items()}}; self.p = None; self.mo()

    def mo(self):
        self.dong(); self.q = queue.Queue()
        self.p = subprocess.Popen(self.lenh, cwd=Path(self.lenh[0]).parent, env=self.mt, stdin=-1, stdout=-1, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        threading.Thread(target=lambda p, q: ([q.put(s.rstrip("\n")) for s in p.stdout], q.put(None)), args=(self.p, self.q), daemon=True).start()
        self.gui("uci"); self.cho("uciok", 60)
        for k, v in self.dat.items(): self.gui(f"setoption name {k} value {v}")
        self.gui("isready")
        if any("ERROR" in d for d in self.cho("readyok", 60)): raise LoiEngine(f"{self.ma}: không nạp được mạng")

    def gui(self, s):
        try: self.p.stdin.write(s + "\n"); self.p.stdin.flush()
        except (OSError, ValueError) as l: raise LoiEngine(f"{self.ma}: engine đã chết") from l

    def cho(self, dau, han):
        ra, het = [], time.monotonic() + han
        while True:
            try: s = self.q.get(timeout=max(.01, het - time.monotonic()))
            except queue.Empty: raise LoiEngine(f"{self.ma}: quá {han} giây không trả lời") from None
            if s is None: raise LoiEngine(f"{self.ma}: engine dừng giữa chừng, dòng cuối {ra[-2:]}")
            ra.append(s)
            if s.startswith(dau): return ra

    def nghi(self, vi_tri, nut=None, ms=None):
        """Trả {'nuoc', 'diem': điểm của bên đang đi (chiếu hết là ±(30000 - số lượt)), 'sau', 'nut', 'bien', 'wdl' nếu engine có}."""
        if self.chi_ms and not ms: ms = max(50, (nut or 10000) // 100)
        self.gui(vi_tri); self.gui(f"go movetime {ms}" if ms else f"go nodes {nut}"); d = self.cho("bestmove", 120 + (ms or 0) / 1000)
        r = {"nuoc": (d[-1].split() + ["(none)"])[1], "diem": None, "sau": None, "nut": None, "bien": [], "wdl": None}
        for s in d:
            w = s.split()
            if s.startswith("info") and "score" in w and "string" not in w[:2]:
                if "multipv" in w and w[w.index("multipv") + 1] != "1": continue
                i = w.index("score"); n = int(w[i + 2]); r["diem"] = n if w[i + 1] == "cp" else (30000 - abs(n)) * (1 if n > 0 else -1)
                for a, b in (("depth", "sau"), ("nodes", "nut")): r[b] = int(w[w.index(a) + 1]) if a in w else r[b]
                r["wdl"] = [int(x) for x in w[w.index("wdl") + 1:w.index("wdl") + 4]] if "wdl" in w else None
                r["bien"] = w[w.index("pv") + 1:] if "pv" in w else r["bien"]
        return r

    def dong(self):
        if self.p and self.p.poll() is None:
            try: self.gui("quit"); self.p.wait(2)
            except (LoiEngine, subprocess.TimeoutExpired): self.p.kill(); self.p.wait()
        if self.p: self.p.stdin.close()

    def __enter__(self): return self
    def __exit__(self, *_): self.dong()
