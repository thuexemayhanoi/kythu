"""Tính Elo từ kết quả đấu. Trong giải, mỗi bộ quân được chơi hai ván đổi màu, nên sai số tính theo cặp ván (năm mức điểm) chứ không theo ván lẻ."""
import math
import random
from collections import defaultdict

DIEM = {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": .5}
elo_cua = lambda p: -400 * math.log10(1 / min(max(p, 1e-6), 1 - 1e-6) - 1)


def theo_cap(cac):
    """Gom ván thành {(a, b): [điểm trung bình của a trong từng cặp ván]}. Ván cùng khóa 'cap' là một cặp."""
    g = defaultdict(list)
    for v in cac: g[v["do"], v["den"], v.get("cap")] .append(v) if v.get("cap") is None else g[(*sorted((v["do"], v["den"])), v["cap"])].append(v)
    ra = defaultdict(list)
    for (x, y, _), ds in g.items():
        a, b = sorted((x, y))
        if a == b: continue
        d = [DIEM[v["kq"]] if v["do"] == a else 1 - DIEM[v["kq"]] for v in ds]; ra[a, b] += [sum(d) / len(d)] if ds[0].get("cap") is not None else d
    return dict(ra)


def doi_dau(ds):
    n = len(ds); tb = sum(ds) / n; se = math.sqrt(sum((x - tb) ** 2 for x in ds) / max(1, n - 1) / n)
    return {"cap": n, "diem": round(tb, 4), "elo": round(elo_cua(tb)), "tu": round(elo_cua(tb - 1.96 * se)), "den": round(elo_cua(tb + 1.96 * se))}


def _khop(cap):
    """Bradley-Terry: tìm Elo của mọi engine cùng lúc, trung bình bằng 0. Thêm nửa ván hòa ảo mỗi cặp để không ra vô cực."""
    ten = sorted({x for k in cap for x in k}); r = dict.fromkeys(ten, 0.0)
    for _ in range(400):
        do, cong = dict.fromkeys(ten, 0.0), dict.fromkeys(ten, 1e-9)
        for (a, b), ds in cap.items():
            n, s = len(ds) + 1, sum(ds) + .5; p = 1 / (1 + 10 ** ((r[b] - r[a]) / 400)); do[a] += s - n * p; do[b] -= s - n * p; w = n * p * (1 - p); cong[a] += w; cong[b] += w
        for x in ten: r[x] += .7 * do[x] / cong[x] * 400 / math.log(10)
        tb = sum(r.values()) / len(r); r = {x: v - tb for x, v in r.items()}
    return r


def bang(cac, lap=200):
    """Bảng xếp hạng chung kèm khoảng tin cậy 95% bằng cách lấy mẫu lại theo cặp ván."""
    cap = theo_cap(cac)
    if not cap: return []
    r = _khop(cap); q = random.Random(1); mau = defaultdict(list)
    for _ in range(lap):
        for x, v in _khop({k: q.choices(d, k=len(d)) for k, d in cap.items()}).items(): mau[x].append(v)
    van = defaultdict(int)
    for v in cac:
        for x in {v["do"], v["den"]}: van[x] += 1
    s = lambda x, t: sorted(mau[x])[int(t * (lap - 1))]
    return [{"engine": x, "elo": round(e), "tu": round(s(x, .025)), "den": round(s(x, .975)), "van": van[x]} for x, e in sorted(r.items(), key=lambda t: -t[1])]


def thang_diem(cac):
    """Khớp thang đổi điểm engine sang xác suất thắng, riêng từng engine, bằng kết quả thật của ván."""
    du = defaultdict(list)
    for v in cac:
        for i, n in enumerate(v["nuoc"]):
            if "s" in n and abs(n["s"]) < 3000: du[v["do"] if i % 2 == 0 else v["den"]].append((n["s"], DIEM[v["kq"]] if i % 2 == 0 else 1 - DIEM[v["kq"]]))
    def mat(ds, k): return -sum(y * math.log(p) + (1 - y) * math.log(1 - p) for s, y in ds for p in [min(max(1 / (1 + math.exp(-s / k)), 1e-6), 1 - 1e-6)])
    ra = {}
    for e, ds in du.items():
        ds = random.Random(1).sample(ds, min(len(ds), 20000)); a, b = 40.0, 4000.0
        for _ in range(40):
            c, d = a + (b - a) * .382, a + (b - a) * .618
            if mat(ds, c) < mat(ds, d): b = d
            else: a = c
        ra[e] = {"thang": round((a + b) / 2), "mau": len(ds)}
    return ra
