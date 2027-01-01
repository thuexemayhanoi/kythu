#!/usr/bin/env python3
"""Tự kiểm skill: kho câu đủ và sạch, bộ chấm bắt được lỗi cài sẵn, và chạy thật trên nhiều ván.
  python3 kiem_thu.py                         kiểm kho và bộ chấm (không cần engine)
  python3 kiem_thu.py --pt a.json b.json ...  thêm: viết và chấm Shorts cho từng file phân tích, đo độ trùng giữa các tập"""
import argparse
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import binh_luan as bl  # noqa: E402
import cham_qa as qa  # noqa: E402
import nhac_may as nm  # noqa: E402

DU = {"A", "B", "D", "E", "U", "V", "T", "n", "q", "b", "b2", "l", "xs", "hp", "tn", "nt", "bien", "p", "p0", "p1", "vc", "con", "muc", "mat", "k", "ly", "pheD", "pheE", "mD", "mE", "giai", "x", "y", "dem", "up", "xe", "cD", "cE", "c", "h1", "h2", "nha", "ngoi", "im"}


def kho():
    c = [x.strip() for _, _, d in bl.dong("chieu-thuc.txt") for x in d.split(";")]; so = {"chieu-thuc": (len(c), 300), "giao-dau": (len(bl.dong("giao-dau.txt")), 100), "tinh-huong": (len(bl.dong("tinh-huong.txt")), 100), "mau-cau": (len(bl.dong("mau-cau.txt")), 200), "mo-ket": (len(bl.dong("mo-ket.txt")), 50), "mau-kiem": (len(bl.dong("mau-kiem.txt")), 50)}
    for t, (co, can) in so.items(): assert co == can, f"{t}: có {co}, cần {can}"
    assert len(set(c)) == 300, "tên chiêu bị trùng"
    for f in sorted(bl.KHO.glob("*.txt")):
        cau = [x[-1] for x in bl.dong(f.name)]; trung = [x for x, k in Counter(cau).items() if k > 1]; assert not trung, f"{f.name}: câu trùng {trung[:2]}"
        for x in cau: la = set(re.findall(r"\{(\w+)\}", x)) - DU; assert not la, f"{f.name}: chỗ trống lạ {la} trong {x!r}"
        chu = "\n".join(cau); cam = re.findall(qa.CAM, chu); assert not cam, f"{f.name}: có tên của tác phẩm bản quyền {cam}"; assert not re.search(r"(?<!thượng )hải[\W_]*đăng", chu.casefold()), f"{f.name}: có tên giọng đọc"
        assert not re.search(r"[—–;:]", chu) or f.name == "chieu-thuc.txt", f"{f.name}: có dấu câu khó đọc"
    for f in sorted(bl.KHO.glob("*.txt")):          # kho câu không được nhắc máy, trừ hai nhóm giới thiệu ván máy tự đấu
        for x in bl.dong(f.name): c = re.sub(r"\{(?:xs|xe)\}", "20", x[-1]); assert x[0] in ("may", "may-mot") or not nm.soi(c), f"{f.name}: câu nhắc máy {nm.soi(c)}: {c}"
    return {t: a for t, (a, _) in so.items()}


PHAM = ["Theo máy đánh giá, bên đỏ đang hơn 350 điểm.", "Máy đề xuất Mã 3 tiến 5.", "Engine phát hiện sát trong 5 nước.", "Theo phân tích của AI thì Đỏ hơn.", "Phần mềm đề xuất lên Sĩ.", "Stockfish nhận định Đen thắng.", "Theo kết quả phân tích, Đỏ dẫn.", "Bộ óc điện tử chọn nước này.", "Vị quân sư sau màn lắc đầu.", "Cửa thắng tụt từ 54 xuống 1.", "Đỏ nắm chín mươi phần trăm.", "Kết quả phân tích cho thấy Đen nguy.",
        "Trừ ba phẩy hai cho Đỏ.", "Cỗ máy không biết mệt thích nước khác.", "Bên Đỏ hơn ba trăm năm mươi điểm.", "Hỏi máy thì máy lắc đầu.", "Ở độ sâu 30, Đen thắng.", "Trí tuệ nhân tạo không đồng ý.", "Thuật toán chọn Xe 2 bình 4.", "Mười hai phần trăm cửa sống!"]
SACH = ["Ai xem cũng định hỏi sao không ăn luôn?", "Chưa ai chiếu ai.", "Cửa lật ra Xe chỉ có 14 phần trăm.", "Hai Xe khống chế lộ 4.", "Năm nước nữa thôi, Hắc Tướng hết đường.", "Hồng Soái hơn một Mã.", "Điểm yếu của Đen nằm ở cánh trái.", "Mấy nước này rối thật.", "Máy quay lùi ra xa.", "Pháo là quân sư của cả bàn cờ.", "Kẻ ra tay là một con Tốt.", "Quân úp ấy có 20 phần trăm là Mã.", "Ở đây, nếu Mã 3 tiến 5, bên đỏ vừa gây áp lực trung lộ, vừa mở ra hướng tấn công."]


def nhac_may():
    """Cổng nhắc máy: câu phạm phải bị bắt, câu sạch không bị oan, đúng mức 3 và 1, và câu viết lại phải sạch."""
    lot = [c for c in PHAM if not nm.soi(c)]; oan = [(c, nm.soi(c)) for c in SACH if nm.soi(c)]; assert not lot and not oan, (lot, oan)
    assert nm.cong(PHAM[:3], "dai")["dat"] and not nm.cong(PHAM[:4], "dai")["dat"] and nm.cong(PHAM[:1], "shorts")["dat"] and not nm.cong(PHAM[:2], "shorts")["dat"]
    srt = "1\n00:00:00,000 --> 00:00:01,000\nTheo máy\n\n2\n00:00:01,000 --> 00:00:02,000\nđánh giá thì Đỏ hơn.\n"; assert len(nm.dem(nm.cau_tu_srt(srt))) == 1, "câu bị cắt làm hai phụ đề thì bỏ lọt"
    for c in PHAM: v = nm.viet_lai(c, ["Thế trận đã nghiêng hẳn."]); assert v and not nm.soi(v), (c, v)
    return {"bat": len(PHAM), "khong_oan": len(SACH)}


def bo_cham(pt):
    """Cài lỗi vào một bản lời đúng: bộ chấm phải trừ điểm từng lỗi."""
    ket = {}
    with tempfile.TemporaryDirectory() as tam:
        ds = bl.viet([pt], 170, bl.TI_LE["mac-dinh"], "shorts"); tong = bl.dat_gio(ds, bl.CAU_HINH["tu_moi_giay"]); bl.xuat(ds, [pt], tam, tong, {"kieu": "shorts", "ti_le_dat": [80, 15, 5], "khung": "1080x1920", "hat": 1, "van": [pt["id"]], "nhan_vat": pt.get("ben") or ["Hồng Soái", "Hắc Tướng"]})
        goc = (Path(tam) / "loi-binh.txt").read_text("utf-8"); sach = qa.cham(tam, [pt]); assert sach["chuyen_mon"] == 10, sach["loi"]
        def thu(ten, f, muc):
            m = f(goc); assert m != goc, f"không cài được lỗi {ten}"; (Path(tam) / "loi-binh.txt").write_text(m, "utf-8"); r = qa.cham(tam, [pt]); ket[ten] = [sach[muc], r[muc]]; assert r[muc] < sach[muc], f"bộ chấm bỏ lọt: {ten}"
        ten_nuoc = next(x["ten"] for x in pt["nuoc"] for c in ds if c["luot"] == x["stt"] and x["ten"] in c["cau"])
        thu("đổi tên nước đi", lambda s: s.replace(ten_nuoc, re.sub(r"\d", lambda m: str(int(m[0]) % 7 + 2), ten_nuoc)), "chuyen_mon")
        if "phần trăm" in goc: thu("bịa con số", lambda s: re.sub(r"(\d+) phần trăm", lambda m: f"{(int(m[1]) + 37) % 90 + 3} phần trăm", s, count=1), "chuyen_mon")
        thu("bịa chiếu bí hoặc lật quân", lambda s: "\n".join((x + " Và lật ra Xe, chiếu bí.") if i == 3 else x for i, x in enumerate(s.splitlines())), "chuyen_mon")
        thu("mượn tên truyện có bản quyền", lambda s: s.replace("ke|", "ke|Như Kiều Phong tái thế. ", 1), "ke_chuyen")
        m = goc.replace("phan|", "phan|Máy chấm Đỏ hơn. ", 2); m = m if m.count("Máy chấm") > 1 else goc.replace("|", "|Máy chấm Đỏ hơn. ", 2); (Path(tam) / "loi-binh.txt").write_text(m, "utf-8"); r = qa.cham(tam, [pt]); ket["nhắc máy hai câu trong Shorts"] = [sach["nhac_may"]["so_doan"], r["nhac_may"]["so_doan"]]; assert not r["nhac_may"]["dat"] and not r["dat"], "bộ chấm bỏ lọt: nhắc máy quá mức"
        cau2 = goc.splitlines(); thu("lặp câu nguyên văn", lambda s: "\n".join(cau2[:-1] + [cau2[0]]), "ke_chuyen")
    return ket


def loat(tep):
    from lam_tap import viet_dat
    ra = []
    with tempfile.TemporaryDirectory() as tam:
        for t in tep: pt = json.loads(Path(t).read_text("utf-8")); ra.append((pt["mon"], pt["id"], viet_dat([pt], Path(tam) / Path(t).stem, "shorts", 45, bl.TI_LE["mac-dinh"], None, Path(tam) / "so.jsonl")))
    n = len(ra); tb = lambda k: round(sum(r[k] for *_, r in ra) / n, 2); return {"tap": n, "dat": sum(r["dat"] for *_, r in ra), "chuyen_mon": tb("chuyen_mon"), "ke_chuyen": tb("ke_chuyen"), "kich_tinh": tb("kich_tinh"), "trung_cao_nhat": max(r["trung_cao_nhat"] for *_, r in ra), "trung_nguyen_van_nhieu_nhat": max(r["cau_trung_nguyen_van"] for *_, r in ra), "mon": dict(Counter(m for m, *_ in ra)), "chua_dat": [(i, [x["ly_do"] for x in r["loi"]] + [f"trùng {r['trung_cao_nhat']} với {r['trung_voi']}"]) for _, i, r in ra if not r["dat"]]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--pt", nargs="*", default=[]); p.add_argument("--ra"); a = p.parse_args(); mau = json.loads((bl.GOC / "assets/phan-tich-mau.json").read_text("utf-8"))
    kq = {"kho": kho(), "nhac_may": nhac_may(), "bo_cham": bo_cham(mau)}
    if a.pt: kq["loat"] = loat(a.pt)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    if a.ra: Path(a.ra).write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", "utf-8")
    sys.exit(bool(kq.get("loat", {}).get("chua_dat")))
