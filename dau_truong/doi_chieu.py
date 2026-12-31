"""Đối chiếu trọng tài của kho với trọng tài C++ của jqe (MIT), một bản viết độc lập. Hai bên phải trùng nhau ở mọi lượt:
bàn cờ, nước hợp lệ, chiếu, quân bị đuổi và kết quả. Cần đã chạy engine/co-up/cai.sh jqe."""
import os
import random
import sys
from pathlib import Path

from .co_up import CoUp, _duoi, bi_chieu, ten_o

GOC = Path(__file__).resolve().parent.parent
JQE = Path(os.environ.get("KHO_ENGINE", GOC / ".cache/engine")) / "co-up/jqe"


class TrongTaiJqe:
    def __init__(self, luat="viet-nam"):
        sys.path.insert(0, str(JQE))
        from jieqi import native, setup
        from .co_up import LUAT
        self.n, self.s = native, setup; self.luat = native.NativeRules(JQE / "build/release/lib/libjieqi_rules.so")
        self.van = native.NativeGame(self.luat, "".join(CoUp(hat=0).b), setup.Color.RED, no_capture_limit=LUAT[luat]["hoa_khong_an"])

    def di(self, nuoc, lat): self.van.advance(nuoc, self.s.Kind(lat) if lat else None)

    def so(self, v):
        """Trả về mô tả chỗ lệch, hoặc None nếu trùng."""
        b, C = "".join(v.b), self.s.Color; ben = (C.RED, C.BLACK); t = self.van.snapshot(); ky = t.status.name
        cua_ta = "ONGOING" if not v.ket_qua else {"1-0": "BLACK_LOSES", "0-1": "RED_LOSES"}.get(v.ket_qua[0], "DRAW")
        if t.board != b: return "bàn cờ khác nhau"
        if ky != cua_ta: return f"kết quả: jqe {ky}, kho {cua_ta} {v.ket_qua}"
        if self.luat.in_check(b, ben[v.ben]) != bi_chieu(v.b, v.ben): return "chiếu khác nhau"
        if not v.ket_qua and sorted(self.luat.legal_moves(b, ben[v.ben])) != sorted(v.nuoc_hop_le()): return "nước hợp lệ khác nhau"
        for i in (0, 1):
            if sorted(self.luat.chase_targets(b, ben[i])) != sorted(ten_o(o) for o in _duoi(b, i)): return "quân bị đuổi khác nhau"


def ngau_nhien(so_van, hat=1, luat="viet-nam", nhay=True):
    """Chơi ngẫu nhiên. Một nửa số ván hay đi lại nước vừa đi, để sinh nhiều thế lặp, chiếu dai và đuổi dai."""
    from collections import Counter
    dem, luot = Counter(), 0
    for g in range(so_van):
        r = random.Random(hat * 1_000_003 + g); v = CoUp(hat=r.getrandbits(64), luat=luat); t = TrongTaiJqe(luat); cu = [None, None]
        while not v.ket_qua:
            h = v.nuoc_hop_le(); i = v.ben; n = r.choice(h)
            if nhay and g % 2:
                if len(v.nuoc) > 30 and cu[i] and cu[i][2:] + cu[i][:2] in h and r.random() < .93: n = cu[i][2:] + cu[i][:2]
                elif r.random() < .5:                     # ưu tiên nước chiếu hoặc đuổi để gặp luật cấm
                    from .co_up import so_o
                    b2 = v.b[:]; ch = []
                    for m in h:
                        o, d = so_o(m[:2]), so_o(m[2:])
                        if b2[o] in "Xx": continue
                        p, q = b2[o], b2[d]; b2[d], b2[o] = p, "."; ch += [m] if bi_chieu(b2, 1 - i) else []; b2[o], b2[d] = p, q
                    n = r.choice(ch or h)
            cu[i] = n; t.di(n, v.di(n)["l"]); luot += 1; lech = t.so(v)
            if lech: raise SystemExit(f"LỆCH ở ván {g} (hạt {v.hat}), lượt {len(v.nuoc)}: {lech}\n{' '.join(x['m'] for x in v.nuoc)}")
        dem[v.ket_qua[1]] += 1
    return {"van": so_van, "luot": luot, "ket_qua": dict(dem.most_common())}
