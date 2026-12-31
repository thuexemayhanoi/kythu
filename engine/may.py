"""Gọi hai engine: Fairy-Stockfish cho cờ tướng, Stockfish 19 cho cờ vua. Cài trước bằng: bash engine/cai.sh

    from may import May
    with May("co-tuong") as m: print(m.cham(fen, so_dong=2))
Máy chỉ chấm điểm và gợi ý biến; ván có thật thì không để máy đổi nước."""
import subprocess
import sys
from pathlib import Path
from luat import KHAI_CUOC, _len, _xuong, doc_nuoc, di, hop_le

KHO = Path(__file__).resolve().parents[1] / ".cache" / "engine"
MANG = "xiangqi-c07e94a5c7cb.nnue"


class May:
    def __init__(self, loai, luong=2, bo_nho=256):
        self.loai = loai; tuong = loai == "co-tuong"; tep = KHO / ("fairy" if tuong else "stockfish")
        if not tep.exists(): raise SystemExit(f"Chưa có {tep.name}. Chạy: bash engine/cai.sh {loai}")
        self.p = subprocess.Popen([str(tep)], cwd=KHO, stdin=-1, stdout=-1, stderr=subprocess.STDOUT, text=True)
        self._gui("uci"); self.ten = next(d[8:] for d in self._doc("uciok") if d.startswith("id name "))
        dat = {"Threads": luong, "Hash": bo_nho}
        if tuong: dat = {"UCI_Variant": "xiangqi", "EvalFile": MANG, "Use NNUE": "true", **dat}
        for k, v in dat.items(): self._gui(f"setoption name {k} value {v}")
        self._gui("ucinewgame\nisready"); self._doc("readyok")

    def _gui(self, s): self.p.stdin.write(s + "\n"); self.p.stdin.flush()

    def _doc(self, den):
        d = []
        for s in self.p.stdout:
            d.append(s.strip())
            if s.startswith(den): return d
            if "ERROR" in s: raise RuntimeError(s.strip())
        raise RuntimeError(f"engine dừng giữa chừng: {d[-3:]}")

    def cham(self, fen=None, so_nut=1_000_000, so_dong=1):
        """Trả các biến tốt nhất. diem: phần trăm Tốt, dương là Đỏ/Trắng hơn; het: số nước tới chiếu bí (âm là Đen/bên kia thắng)."""
        fen = fen or KHAI_CUOC[self.loai]; ben = 1 if fen.split()[1] == "w" else -1; ra = _xuong if self.loai == "co-tuong" else str
        n = len(hop_le(self.loai, fen))
        if not n: return []
        self._gui(f"setoption name MultiPV value {min(so_dong, n)}\nposition fen {fen}\ngo nodes {so_nut}"); kq = {}
        for d in self._doc("bestmove"):
            if " pv " not in d or " score " not in d: continue
            a = d.split(); i = a.index("score"); v = int(a[i + 2]) * ben; mate = a[i + 1] == "mate"
            kq[int(a[a.index("multipv") + 1])] = dict(diem=None if mate else v, het=v if mate else None, do_sau=int(a[a.index("depth") + 1]), bien=[ra(x) for x in a[a.index("pv") + 1:]])
        return [kq[i] for i in sorted(kq)]

    def dong(self): self._gui("quit"); self.p.wait(timeout=10)
    def __enter__(self): return self
    def __exit__(self, *a): self.dong()


if __name__ == "__main__":      # thử nhanh: python3 engine/may.py co-tuong [FEN]
    loai = sys.argv[1]; fen = " ".join(sys.argv[2:]) or KHAI_CUOC[loai]
    with May(loai) as m:
        print(m.ten)
        for d in m.cham(fen, so_dong=3):
            f, ten = fen, []
            for x in d["bien"][:5]: ten.append(doc_nuoc(loai, f, x)); f = di(loai, f, x)
            print(f"chiếu bí sau {d['het']}" if d["het"] is not None else f"{d['diem'] / 100:+.2f}", f"(sâu {d['do_sau']})", " | ".join(ten))
