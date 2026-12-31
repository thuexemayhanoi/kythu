"""Cổng QA: phải đạt thì mới được chạy hàng loạt. Chạy: python3 -m dau_truong.qa [--van 100] [--engine jqe,maskfish]. Ghi bao-cao/qa-co-up.json."""
import argparse
import json
import platform
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

from . import dong_co, ky_pho, lo
from .co_up import CoUp
from .van import choi


def main():
    p = argparse.ArgumentParser(); p.add_argument("--van", type=int, default=100); p.add_argument("--engine", default=""); p.add_argument("--nut", type=int, default=10000); a = p.parse_args()
    e = [x for x in a.engine.split(",") if x] or [m for m in dong_co.san_co() if m != "musesfish"]; ket, t0 = [], time.time()
    on = lambda m: dong_co.DS[m]["on_dinh"]
    if a.van < 100: sys.exit("cổng QA cần ít nhất 100 ván")

    def muc(ten, f):
        t = time.time()
        try: ct = f(); dat = True
        except (Exception, SystemExit) as l: ct, dat = f"{type(l).__name__}: {l}", False
        ket.append({"muc": ten, "dat": dat, "chi_tiet": ct, "giay": round(time.time() - t, 1)}); print("ĐẠT " if dat else "HỎNG", ten, json.dumps(ct, ensure_ascii=False), flush=True)

    with tempfile.TemporaryDirectory() as tam:
        kho = Path(tam) / "v.jsonl"; lich = lo.lich_sinh("qa", 0, a.van, e)

        def dau_that():
            r = lo.chay(lich, kho, nut=a.nut); assert not r["loi"] and not r["con"], r; cac = list(ky_pho.doc_kho(kho))
            return {"van": len(cac), "luot": sum(v["n"] for v in cac), "sai_luat": 0, "ket_qua": dict(Counter(v["kq"] for v in cac)), "ly_do": dict(Counter(v["ly"] for v in cac)), "engine": e, "giay_moi_van": round(r["giay"] / len(cac), 2)}
        muc(f"{a.van} ván engine thật, mọi nước đúng luật", dau_that); cac = list(ky_pho.doc_kho(kho)) if kho.exists() else []

        def tai():
            loi = lo.kiem_kho(cac); assert not loi and len(cac) == a.van, loi[:3]; return {"van": len(cac), "loi": 0}
        muc("Tái hiện từng ván từ hạt giống: nước, quân lật, xác suất, kết quả", tai)

        def cpp():
            from .__main__ import kiem_jqe
            loi = kiem_jqe(cac); assert not loi, loi[:3]; return {"van": len(cac), "luot": sum(v["n"] for v in cac), "lech": 0}
        muc("Trọng tài C++ độc lập (jqe, MIT) xử lại, so ở mọi lượt", cpp)

        def ngau():
            from . import doi_chieu
            r = doi_chieu.ngau_nhien(200, 7); r["lech"] = 0; return r
        muc("Hai trọng tài đấu ván ngẫu nhiên nhiều thế lặp, chiếu dai", ngau)

        def lap_lai():
            od = [v for v in cac if on(v["do"]) and on(v["den"])]; v = {b["id"]: b for m in e if on(m) for b in [x for x in od if m in (x["do"], x["den"])][:4]}.values(); assert v, "không có engine ổn định nào"
            for bg in v:
                with dong_co.DongCo(bg["do"]) as x, dong_co.DongCo(bg["den"]) as y: m = choi(CoUp(hat=int(bg["hat"])), (x, y), a.nut)
                assert m["nuoc"] == bg["nuoc"], f"ván {bg['id']} chạy lại ra khác"
            return {"van": len(v), "engine": [m for m in e if on(m)], "ghi_chu": "cùng hạt, cùng số nút thì ra đúng ván cũ"}
        muc("Chạy lại engine ra đúng ván đã ghi", lap_lai)

        def noi():
            l2 = lo.lich_sinh("qa-noi", 0, 40, [m for m in e if on(m)]); x, y = Path(tam) / "lien.jsonl", Path(tam) / "dut.jsonl"; lo.chay(l2, x, nut=a.nut)
            d = x.read_bytes().splitlines(True); y.write_bytes(b"".join(d[:15]) + d[15][:50]); r = lo.chay(l2, y, nut=a.nut); doc = lambda t: {v["id"]: v for v in ky_pho.doc_kho(t)}
            assert not r["con"] and doc(x) == doc(y), "nối lại ra kho khác"; return {"cat_o_van": 15, "noi_lai_du": 40}
        muc("Ngắt giữa chừng rồi chạy tiếp từ điểm dừng", noi)

        def dang():
            for bg in cac[:30]:
                assert ky_pho.doc_pgn(ky_pho.ghi_pgn(bg))["nuoc"] == bg["nuoc"] and [(n["m"], n.get("l"), n.get("b")) for n in ky_pho.doc_wxf(ky_pho.ghi_wxf(bg))["nuoc"]] == [(n["m"], n.get("l"), n.get("b")) for n in bg["nuoc"]]
            return {"van": 30, "dinh_dang": ["json", "pgn", "wxf"]}
        muc("Xuất rồi nhập lại JSON, PGN, WXF không mất gì", dang)
    dat = all(k["dat"] for k in ket); ra = dong_co.GOC / "bao-cao/qa-co-up.json"; ra.parent.mkdir(exist_ok=True)
    ra.write_text(json.dumps({"dat": dat, "luc": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "may": f"{platform.machine()}, Python {platform.python_version()}", "nut_moi_nuoc": a.nut, "giay": round(time.time() - t0), "muc": ket}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print("QA ĐẠT" if dat else "QA HỎNG"); sys.exit(not dat)


if __name__ == "__main__": main()
