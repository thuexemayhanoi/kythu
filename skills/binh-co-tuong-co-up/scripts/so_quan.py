#!/usr/bin/env python3
"""Sổ quân cờ úp: từng lượt, mỗi bên có gì trên mặt, còn gì trong nắp, lật tiếp ra quân mạnh bao nhiêu phần trăm.

  python3 so_quan.py <mã ván hoặc mã clip> [--tu 20] [--den 32] [--json]        (chạy trong kho kythu)

Chỉ tính bằng điều người xem được thấy: quân đã lật. Quân bị bắt lúc còn úp vẫn nằm trong phần chưa biết, không lộ ra ở đây.
Cột 'nắp kẹt' là số quân úp của bên tới lượt không đi được nước nào."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

KHO = next((p for p in [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents] if (p / "studio/van.py").exists() and (p / "dau_truong/co_up.py").exists()), None)
if not KHO: sys.exit("Cần chạy trong kho kythu (thấy studio/van.py và dau_truong/co_up.py). Nơi khác: đếm tay theo references/co-up.md, mục Sổ quân.")
sys.path.insert(0, str(KHO))
from studio import kenh  # noqa: E402
from studio.van import Van, o_ten, pp, tim  # noqa: E402

DU = {"R": 2, "C": 2, "N": 2, "B": 2, "A": 2, "P": 5}; TEN = {"R": "Xe", "C": "Pháo", "N": "Mã", "B": "Tượng", "A": "Sĩ", "P": "Tốt"}; MANH = "RCN"; BEN = ("Hồng Soái", "Hắc Tướng")


def so(v):
    """Trả danh sách theo thế cờ: phần tử i là sổ sau nước i."""
    b = pp.ban_dau(v.v); ra = [Counter(), Counter()]; kq = []
    for i in range(len(v.nuoc) + 1):
        if i:
            n = v.nuoc[i - 1]; b.di(n.m)
            if n.lat: ra[n.ben][n.lat] += 1
        the = v.the[i]; d = {"luot": i, "ben": []}; di = {m[:2] for m in b.hop_le()}; toi = v.toi_luot(i)
        for p in (0, 1):
            mat = Counter(q.ma for q in the.values() if q.ben == p and q.ma not in "XK"); nap = [o for o, q in the.items() if q.ben == p and q.ma == "X"]; con = {k: DU[k] - ra[p][k] for k in DU}; tong = sum(con.values())
            d["ben"].append({"ten": BEN[p], "mat": {TEN[k]: mat[k] for k in "RCNBAP" if mat[k]}, "nap": len(nap), "mat_nap": tong - len(nap), "chua_ro": {TEN[k]: n for k, n in con.items() if n}, "lat_ra": {TEN[k]: round(100 * con[k] / tong) for k in MANH} if nap else {}, "nap_ket": sum(o_ten(o, "co-up") not in di for o in nap) if p == toi else None})
        kq.append(d)
    return kq


def dong(d, v):
    i = d["luot"]; n = v.nuoc[i - 1] if i else None; s = [f"lượt {i}" + (f": {BEN[n.ben]} {n.ten}" + (f", lật ra {TEN[n.lat]} (cửa {n.xs}%)" if n.lat else "") + (", bắt quân" if n.bat else "") + (", chiếu" if n.chieu else "") if n else ": thế đầu")]
    for x in d["ben"]:
        s.append(f"   {x['ten']:<10} trên mặt: {', '.join(f'{k} {c}' for k, c in x['mat'].items()) or 'chưa có'} · nắp còn {x['nap']}" + (f", mất {x['mat_nap']} nắp chưa rõ quân gì" if x["mat_nap"] else "") + (f", kẹt {x['nap_ket']}" if x["nap_ket"] else "") + (" · lật tiếp ra " + ", ".join(f"{k} {c}%" for k, c in x["lat_ra"].items()) if x["lat_ra"] else ""))
    return "\n".join(s)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("ma"); p.add_argument("--tu", type=int, default=0); p.add_argument("--den", type=int); p.add_argument("--json", action="store_true"); x = p.parse_args()
    ma = kenh.the(x.ma)["van"].split()[0] if kenh.la_ma(x.ma) else x.ma; v = Van(*tim(ma, "co-up")); ds = [d for d in so(v) if x.tu <= d["luot"] <= (x.den if x.den is not None else len(v.nuoc))]
    print(json.dumps(ds, ensure_ascii=False, indent=1) if x.json else "\n".join(dong(d, v) for d in ds))


if __name__ == "__main__": main()
