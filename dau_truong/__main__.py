"""Lệnh: python3 -m dau_truong <lệnh>. Thêm -h sau lệnh để xem tham số."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from . import dong_co, elo, ky_pho, lo
from .co_up import LUAT, CoUp
from .van import choi, tai_hien

GOC = dong_co.GOC
in_ra = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1))
ds = lambda s: [x for x in s.split(",") if x]


def tep_kho(cac):
    ra = []
    for p in map(Path, cac): ra += sorted(x for x in p.rglob("*.jsonl*")) if p.is_dir() else [p]
    return ra


def main():
    p = argparse.ArgumentParser(prog="python3 -m dau_truong", description=__doc__); q = p.add_subparsers(dest="lenh", required=True)
    def lenh(ten, giup, *o):
        a = q.add_parser(ten, help=giup, description=giup)
        for x in o: a.add_argument(*x[0], **x[1])
    A = lambda *n, **k: (n, k)
    gh = [A("--nut", type=int, help="số nút mỗi nước (tái hiện được chính xác)"), A("--ms", type=int, help="mili giây mỗi nước (công bằng khi đo Elo)"), A("--luat", default="viet-nam", choices=list(LUAT)), A("--nhanh", type=int, help="số ván chạy song song")]
    lenh("engine", "Liệt kê engine đã cài và thử mỗi engine một nước")
    lenh("dau", "Cho hai engine chơi một ván, in WXF", A("do"), A("den"), A("--hat", type=int, default=1), A("--ra", help="file .json, .pgn hoặc .wxf"), *gh)
    lenh("sinh", "Sinh ván độc lập, mỗi ván một bộ quân. Chạy lại là làm tiếp", A("--bo", default="bo-1"), A("--tu", type=int, default=0), A("--den", type=int, required=True), A("--engine", type=ds, default=["jqe", "maskfish"]), A("--ra", required=True), A("--han-phut", type=float), *gh)
    lenh("giai", "Giải vòng tròn, mỗi bộ quân hai ván đổi màu", A("--bo", default="giai-1"), A("--engine", type=ds, required=True), A("--cap", type=int, default=50), A("--manh", default="0/1", help="phần i/n khi chia nhiều máy"), A("--ra", required=True), A("--han-phut", type=float), *gh)
    lenh("elo", "Bảng Elo từ các file ván", A("tep", nargs="+"))
    lenh("kiem", "Tái hiện từng ván trong file hoặc thư mục, thêm --jqe để hỏi cả trọng tài C++", A("tep", nargs="+"), A("--jqe", action="store_true"))
    lenh("gop", "Gộp các mảnh thành bộ ván hoàn chỉnh, kiểm từng ván trước khi ghi", A("tep", nargs="+"), A("--ra", required=True), A("--can", type=int, required=True), A("--moi-phan", type=int, default=500), A("--giai", action="store_true", help="đây là các mảnh của một giải: ghi thêm bảng Elo"))
    lenh("xuat", "Xuất một ván trong kho sang json, pgn, wxf", A("tep"), A("id"), A("ra"))
    lenh("nhap", "Đọc file json, pgn, wxf, kiểm rồi ghi nối vào kho .jsonl", A("tep", nargs="+"), A("--ra", required=True))
    lenh("jqe", "Kiểm kho JQE Results bằng trọng tài của ta", A("thu_muc"), A("--toi-da", type=int))
    lenh("doi-chieu", "So trọng tài Python với trọng tài C++ trên ván ngẫu nhiên", A("--van", type=int, default=200), A("--hat", type=int, default=1), A("--luat", default="viet-nam", choices=list(LUAT)))
    lenh("matrix", "Ghi lại Master Matrix")
    lenh("hieu-chuan", "Khớp thang điểm từng engine từ kết quả giải, rồi tính lại xác suất thắng trong kho ván", A("bang"), A("bo"))
    lenh("bao-cao", "Ghi lại docs/BAO-CAO-QA.md từ số liệu trong kho")
    a = p.parse_args()
    if a.lenh in ("dau", "sinh", "giai") and not (a.nut or a.ms): a.nut = 10000
    if a.lenh == "engine":
        for m in dong_co.san_co():
            with dong_co.DongCo(m) as e: r = e.nghi(CoUp(hat=1).vi_tri(0), nut=10000); print(f"{m:10} {r['nuoc'][:4]}  điểm {r['diem']}  sâu {r['sau']}")
    elif a.lenh == "dau":
        with dong_co.DongCo(a.do) as x, dong_co.DongCo(a.den) as y: bg = choi(CoUp(hat=a.hat, luat=a.luat), (x, y), a.nut, a.ms)
        tai_hien(bg); Path(a.ra).write_text(ky_pho.GHI[Path(a.ra).suffix](bg), "utf-8") if a.ra else print(ky_pho.ghi_wxf(bg)); print(bg["kq"], bg["ly"], f"{bg['n']} lượt")
    elif a.lenh in ("sinh", "giai"):
        if a.lenh == "sinh": lich = lo.lich_sinh(a.bo, a.tu, a.den, a.engine)
        else: i, n = map(int, a.manh.split("/")); lich = [v for v in lo.lich_giai(a.bo, a.engine, a.cap) if (int(v["cap"]) + sum(map(ord, v["id"].rsplit("-", 2)[0]))) % n == i]
        r = lo.chay(lich, a.ra, a.luat, a.nut, a.ms, a.nhanh, a.han_phut); in_ra(r); sys.exit(1 if r["loi"] else 75 if r["con"] else 0)
    elif a.lenh == "elo":
        cac = [v for t in tep_kho(a.tep) for v in ky_pho.doc_kho(t)]; in_ra(bang_elo(cac))
    elif a.lenh == "kiem":
        cac = [v for t in tep_kho(a.tep) for v in ky_pho.doc_kho(t)]; loi = lo.kiem_kho(cac)
        if a.jqe: loi += kiem_jqe(cac)
        print(*loi, sep="\n"); print(f"{len(cac)} ván, {sum(v['n'] for v in cac)} lượt, {len(loi)} lỗi"); sys.exit(bool(loi))
    elif a.lenh == "gop": gop(a)
    elif a.lenh == "xuat":
        bg = next((v for v in ky_pho.doc_kho(a.tep) if str(v.get("id")) == a.id), None) or sys.exit("không thấy ván này"); tai_hien(bg); Path(a.ra).write_text(ky_pho.GHI[Path(a.ra).suffix](bg), "utf-8")
    elif a.lenh == "nhap":
        with open(a.ra, "a", encoding="utf-8") as f:
            for t in map(Path, a.tep): f.write(ky_pho.gon(ky_pho.DOC[t.suffix](t.read_text("utf-8"))) + "\n"); print("đã nhập", t.name)
    elif a.lenh == "jqe":
        dem = Counter()
        for t in tep_kho([a.thu_muc]):
            if t.name.startswith("games"):
                for i, r in enumerate(ky_pho.doc_kho(t)):
                    if a.toi_da and i >= a.toi_da: break
                    if r["reason"] == "TIME_FORFEIT": dem["bỏ qua: hết giờ"] += 1; continue
                    bg = ky_pho.tu_jqe(r); tai_hien(bg); dem["khớp"] += 1; dem["lượt"] += bg["n"]
        in_ra(dict(dem))
    elif a.lenh == "doi-chieu":
        from . import doi_chieu
        in_ra(doi_chieu.ngau_nhien(a.van, a.hat, a.luat))
    elif a.lenh == "matrix":
        from . import matrix
        print(matrix.ghi())
    elif a.lenh == "hieu-chuan": hieu_chuan(Path(a.bang), Path(a.bo))
    elif a.lenh == "bao-cao":
        from . import bao_cao
        print(bao_cao.ghi())


def bang_elo(cac):
    return {"van": len(cac), "gioi_han": sorted({v["gh"] for v in cac}), "bang": elo.bang(cac), "doi_dau": {f"{x} gặp {y}": elo.doi_dau(d) for (x, y), d in sorted(elo.theo_cap(cac).items())}, "thang_diem": elo.thang_diem(cac)}


def kiem_jqe(cac):
    """Cho trọng tài C++ của jqe xử lại từng ván, so ở mọi lượt."""
    from .doi_chieu import TrongTaiJqe
    from .van import dung_lai
    loi = []
    for bg in cac:
        v, t = dung_lai(bg), TrongTaiJqe(bg["luat"])
        for n in bg["nuoc"]:
            t.di(n["m"], v.di(n["m"])["l"])
            if (x := t.so(v)): loi.append(f"ván {bg.get('id')} lượt {len(v.nuoc)}: {x}"); break
    return loi


def hieu_chuan(bang, bo):
    """Điểm Tốt của mỗi engine to nhỏ khác nhau, nên p phải tính theo thang riêng. Chỉ đổi p; nước đi, quân lật, điểm gốc giữ nguyên."""
    import hashlib
    thang = {e: x["thang"] for e, x in json.loads(bang.read_text("utf-8"))["thang_diem"].items() if x["mau"] >= 2000}; tk = json.loads((bo / "tong-ket.json").read_text("utf-8"))
    for t in tk["tep"]:
        cac = list(ky_pho.doc_kho(bo / t["tep"]))
        for v in cac:
            for i, n in enumerate(v["nuoc"]):
                e = v["do"] if i % 2 == 0 else v["den"]
                if "s" in n and e in thang: n["p"] = round(dong_co.xac_suat_thang(n["s"], thang[e]), 3)
        ky_pho.ghi_kho(bo / t["tep"], cac); t["sha256"] = hashlib.sha256((bo / t["tep"]).read_bytes()).hexdigest()
    tk["thang_xac_suat"] = thang; (bo / "tong-ket.json").write_text(json.dumps(tk, ensure_ascii=False, indent=1) + "\n", "utf-8"); (GOC / "engine/co-up/thang.json").write_text(json.dumps(thang, indent=1) + "\n", "utf-8"); in_ra(thang)


def gop(a):
    import hashlib
    van = {}
    for t in tep_kho(a.tep):
        for v in ky_pho.doc_kho(t):
            if van.setdefault(v["id"], v) != v: sys.exit(f"ván {v['id']} có hai bản khác nhau")
    cac = [van[k] for k in sorted(van)]; loi = lo.kiem_kho(cac); trung = 0 if a.giai else len(cac) - len({v["hat"] for v in cac})
    if loi or trung or len(cac) != a.can: print(*loi[:20], sep="\n"); sys.exit(f"KHÔNG GỘP: {len(cac)}/{a.can} ván, {len(loi)} lỗi, {trung} bộ quân trùng")
    ra, tep = Path(a.ra), []
    for t in ra.glob("phan-*.jsonl.gz"): t.unlink()
    for i in range(0, len(cac), a.moi_phan):
        t = ra / f"phan-{i // a.moi_phan:03d}.jsonl.gz"; ky_pho.ghi_kho(t, cac[i:i + a.moi_phan]); tep.append({"tep": t.name, "tu": cac[i]["id"], "den": cac[min(i + a.moi_phan, len(cac)) - 1]["id"], "sha256": hashlib.sha256(t.read_bytes()).hexdigest()})
    n = sum(v["n"] for v in cac); lat = [x for v in cac for x in v["nuoc"] if x.get("l")]
    tk = {"bo": cac[0]["bo"], "van": len(cac), "luot": n, "bo_quan_khac_nhau": len({v["hat"] for v in cac}), "luat": cac[0]["luat"], "gioi_han": cac[0]["gh"], "ket_qua": dict(Counter(v["kq"] for v in cac)), "ly_do": dict(Counter(v["ly"] for v in cac).most_common()),
          "cap_engine": {f"{x} gặp {y}": c for (x, y), c in sorted(Counter((v["do"], v["den"]) for v in cac).items())}, "lan_lat_quan": len(lat), "quan_lat": dict(Counter(x["l"] for x in lat).most_common()), "quan_up_bi_bat": sum(bool(x.get("bu")) for v in cac for x in v["nuoc"]),
          "co_diem": sum("s" in x for v in cac for x in v["nuoc"]), "loi": 0, "tep": tep}
    if a.giai: (ra / "bang-elo.json").write_text(json.dumps(bang_elo(cac), ensure_ascii=False, indent=1) + "\n", "utf-8")
    (ra / "tong-ket.json").write_text(json.dumps(tk, ensure_ascii=False, indent=1) + "\n", "utf-8"); in_ra({k: v for k, v in tk.items() if k != "tep"})


if __name__ == "__main__": main()
