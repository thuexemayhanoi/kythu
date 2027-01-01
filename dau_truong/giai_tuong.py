"""Giải đấu nội bộ cờ tướng: vòng tròn, mỗi thế mở màn lấy từ ván thật (8 nước đầu), đánh hai ván đổi màu, cùng thời gian mỗi nước, một luồng mỗi engine.

  python3 -m dau_truong.giai_tuong --cap 10 --ms 100            chơi tiếp nếu đang dở
  python3 -m dau_truong.giai_tuong --bang                       chỉ tính lại bảng
Kết quả: ky-pho/co-tuong-giai/van.jsonl (mọi nước đi, đi lại được) và bang-elo.json. Trọng tài là thư viện luật của Fairy-Stockfish, không phải engine đang đấu.
Ván quá 300 lượt xử hòa. Elo là tương đối trong nhóm này, ở mức thời gian này; không so được với bảng Elo nơi khác."""
import argparse
import json
import multiprocessing as mp
import os
import time
from itertools import combinations

from . import elo, lo, may_tuong as mt
from .dong_co import GOC, LoiEngine
from .tro_choi import SaiLuat, tao

O = GOC / "ky-pho/co-tuong-giai"; HAN = 300


def the_mo(n):
    """n thế mở màn khác nhau, mỗi thế từ một ván thật, chọn cố định theo mã ván."""
    ra = {}
    for t in sorted((GOC / "ky-pho/co-tuong").glob("*.json")):
        d = json.loads(t.read_text("utf-8"))
        if isinstance(d, dict) and len(d.get("moves", [])) > 30: ra.setdefault(tuple(mt.doi_hang(x, 1) for x in d["moves"][:8]), t.stem)
    return [(m, list(k)) for k, m in ra.items()][:n]


def choi(viec):
    v, mo, ms = viec; loi = []
    for _ in range(2):
        try:
            with mt.MayTuong(v["do"], bo_nho=32) as a, mt.MayTuong(v["den"], bo_nho=32) as b:
                t = tao("co-tuong"); [t.di(x) for x in mo]; ghi = [{"m": x} for x in mo]; hai = (a, b)
                while not t.ket_qua and len(ghi) < HAN:
                    e = hai[t.ben]; r = e.nghi(t.vi_tri(0), ms=ms)
                    try: t.di(r["nuoc"])
                    except SaiLuat as l: return {**v, "nuoc": ghi, "kq": "0-1" if t.ben == 0 else "1-0", "ly": f"{e.ma} đi sai luật: {l}", "n": len(ghi)}
                    ghi.append({"m": r["nuoc"], "s": r["diem"], "d": r["sau"]})
                kq, ly = t.ket_qua or ("1/2-1/2", "quá 300 lượt"); return {**v, "nuoc": ghi, "kq": kq, "ly": ly, "n": len(ghi)}
        except LoiEngine as l: loi.append(str(l))
    return {**v, "loi": loi}


def bang(cac):
    sai = {}
    for v in cac:
        if "sai luật" in v["ly"]: m = v["ly"].split()[0]; sai[m] = sai.get(m, 0) + 1
    return {"van": len(cac), "gioi_han": sorted({v["gh"] for v in cac}), "may_do": os.uname().machine + f", {os.cpu_count()} lõi", "bang": elo.bang(cac), "doi_dau": {f"{x} gặp {y}": elo.doi_dau(d) for (x, y), d in sorted(elo.theo_cap(cac).items())}, "ket_thuc": {k: sum(v["ly"] == k for v in cac) for k in sorted({v["ly"] for v in cac if "sai luật" not in v["ly"]})}, "di_sai_luat": sai, "luu_y": "Elo tương đối trong nhóm, trung bình bằng 0. tu, den là khoảng tin cậy 95% lấy mẫu lại theo cặp ván."}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--cap", type=int, default=10); p.add_argument("--ms", type=int, default=100); p.add_argument("--engine", default=""); p.add_argument("--bang", action="store_true"); a = p.parse_args(); tep = O / "van.jsonl"; O.mkdir(parents=True, exist_ok=True); xong = lo.da_co(tep)
    if not a.bang:
        ds = [x for x in a.engine.split(",") if x] or mt.san_co(); mo = the_mo(a.cap); viec = [({"id": f"{x}-{y}-{m}-{a.ms}", "mon": "co-tuong", "cap": m, "do": x, "den": y, "gh": f"movetime {a.ms}"}, n, a.ms) for k in range(len(mo)) for m, n in [mo[k]] for s, t in combinations(ds, 2) for x, y in ((s, t), (t, s))]; viec = [v for v in viec if v[0]["id"] not in xong]; t0 = time.time()
        with open(tep, "a", encoding="utf-8") as f, mp.Pool(max(1, os.cpu_count())) as pool:
            for i, v in enumerate(pool.imap_unordered(choi, viec), 1):
                if "loi" in v: print("LỖI", v["id"], v["loi"], flush=True); continue
                f.write(json.dumps(v, ensure_ascii=False, separators=(",", ":")) + "\n"); f.flush(); xong[v["id"]] = v
                if i % 20 == 0: print(f"{i}/{len(viec)} ván, {time.time() - t0:.0f} giây", flush=True)
    r = bang(list(xong.values())); (O / "bang-elo.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", "utf-8")
    for x in r["bang"]: print(f"{x['engine']:10} {x['elo']:+5d}  [{x['tu']:+d}, {x['den']:+d}]  {x['van']} ván")
    print(r["ket_thuc"], r["di_sai_luat"])


if __name__ == "__main__": main()
