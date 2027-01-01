#!/usr/bin/env python3
"""Chấm lời bình: đối chiếu từng nước đi, từng con số, từng tên quân với phan-tich.json, rồi chấm kể chuyện, kịch tính và độ trùng với các tập trước.

  python3 cham_qa.py ra/tap-1 --pt ra/phan-tich.json [--so so-cau.jsonl] [--ghi-so]

Sửa vài chữ thì sửa loi-binh.txt, giữ nguyên số dòng. Viết lại nhiều thì sửa ban-thao.txt rồi chạy soan.py.
Điểm do máy chấm theo quy tắc ghi ở references/qa.md. Điểm nghe hay hay không thì vẫn phải có người nghe. Thoát mã 1 nếu chưa đạt."""
import argparse
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chuyen_gia as cg  # noqa: E402
import nhac_may  # noqa: E402
from binh_luan import KHO, bam, dong, so_tu  # noqa: E402

NGUONG = {"chuyen_mon": 9, "ke_chuyen": 8, "kich_tinh": 8, "binh_luan": 9}          # binh_luan: trung bình ba điểm, chủ kênh đòi từ 9
CO = re.compile(r"\b(?:xe|pháo|mã|tốt|sĩ|tượng|vua|hậu|quân|nước|chiếu|lộ|cung|sông|hiệp|lượt|thế cờ|thế trận|ván cờ|bàn cờ|trung lộ|ngòi|đáy|biên|góc|cột|ô|thí|nhập thành|phòng thủ|tấn công|khai cuộc|trung cuộc|tàn cuộc|ưu thế|cân bằng|cân sức|ngang nhau|chủ động|thế công|thế thủ|cánh trái|cánh phải|cửa thắng|đường lui|kẽ hở|sai lầm)\b"); TRUNG_TOI_DA = {"shorts": .25, "dai": .30}
QUAN = ["Tướng", "Sĩ", "Tượng", "Mã", "Xe", "Pháo", "Tốt", "Vua", "Hậu", "Phi Xa", "Giác Hành", "Kim Tướng", "Ngân Tướng", "Quế Mã", "Hương Xa", "Long Vương", "Long Mã"]
NUOC_XQ = r"(?:Tướng|Sĩ|Tượng|Mã|Xe|Pháo|Tốt)(?: úp)?(?: \d| trước| sau| giữa| thứ \d)(?: úp)? (?:tiến|thoái|bình) \d"
NUOC_VUA = r"(?:(?:Vua|Hậu|Xe|Tượng|Mã|Tốt)(?: [a-h][1-8])?(?: bắt)? [a-h][1-8](?: phong \w+)?|nhập thành (?:gần|xa))"
NUOC_KHAC = r"(?:(?:[A-ZĐ]\w+ ?){1,2}từ [a-i]\d+ tới [a-i]\d+|thả [A-ZĐ]\w+(?: \w+)? xuống [a-i]\d|nước [A-Ta-t]\d+)"
CAM = "|".join(["Kim Dung", "Cổ Long", "Lệnh Hồ", "Quách Tĩnh", "Hoàng Dung", "Dương Quá", "Tiểu Long Nữ", "Trương Vô Kỵ", "Kiều Phong", "Đoàn Dự", "Hư Trúc", "Độc Cô", "Đông Phương Bất Bại", "Vi Tiểu Bảo", "Lý Tầm Hoan", "Sở Lưu Hương", "Lục Tiểu Phụng", "Hàng Long", "Đả Cẩu", "Lăng Ba Vi Bộ", "Lục Mạch", "Nhất Dương Chỉ",
                "Cửu Âm", "Cửu Dương", "Đại Na Di", "Quỳ Hoa", "Tịch Tà", "Ngọc Nữ", "Đồ Long", "Ỷ Thiên", "Hấp Tinh", "Bắc Minh", "Thiên Ngoại Phi Tiên", "Tiểu Lý Phi Đao", "Hoa Sơn", "Võ Đang", "Thiếu Lâm", "Cái Bang", "Minh Giáo", "Đào Hoa Đảo", "Tuyệt Tình", "Toàn Chân", "Nga Mi", "Côn Luân", "Vạn Kiếm Quy Tông", "Như Lai Thần Chưởng"])
chuan = lambda s, ten: re.sub(r"\d+", "#", re.sub(rf"{NUOC_XQ}|{NUOC_VUA}|{NUOC_KHAC}", "<nuoc>", re.sub("|".join(map(re.escape, ten)), "<ten>", s))).lower()
bam4 = lambda s: {tuple(w[i:i + 4]) for w in [re.findall(r"[\w<>#]+", s)] for i in range(len(w) - 3)}


def ten_chieu(): return {x.strip() for _, _, c in dong("chieu-thuc.txt") for x in c.split(";")}


def _ly(y, mon): return [s for b in (0, 1) for s in cg.ly_do(y["the"], mon, b)] if y.get("the") and mon in cg.MAU else []          # quân nêu trong lý do đọc từ bàn cờ


def chuyen_mon(ds, pts):
    loi, n = [], {p["id"]: p["nuoc"] for p in pts}; chieu = ten_chieu()
    for c in ds:
        x = n[c["van"]]; k = c["luot"]; quanh = x[max(0, k - 2):k + 1] if k else x; s = c["cau"]
        for t in sorted(chieu, key=len, reverse=True): s = s.replace(t, "")
        if c["loai"] in ("C", "CK") and k == len(x): quanh = x                              # câu tổng kết được nhắc lại nước bất kỳ
        duoc = {v for y in quanh for v in (y["ten"], y.get("ten_tot"), y.get("ten_dap"), *(y.get("bien") or [])) if v}
        nuoc = re.findall(rf"{NUOC_XQ}|{NUOC_KHAC}" if pts[0]["mon"] != "co-vua" else NUOC_VUA, s)
        for m in nuoc:
            if m.strip() not in duoc and not any(m.strip() in d or d in m for d in duoc): loi.append((2, c["id"], f"nước {m!r} không có trong ván quanh lượt {k}"))
        so = {round(100 * v) for y in quanh for p in (y.get("p0"), y.get("p1"), y.get("wr1"), y.get("wr0")) if p is not None for v in (p, 1 - p)} | {y.get("xs") for y in quanh} | {(y.get("be") or {}).get("xe") for y in quanh}
        for m in re.findall(r"(\d+) phần trăm|từ (\d+) (?:sang|xuống|chuyển|tụt|lên)", s):
            v = int(m[0] or m[1])
            if not any(q is not None and abs(max(1, min(99, q)) - v) <= 1 for q in so): loi.append((2, c["id"], f"con số {v} phần trăm không khớp số liệu lượt {k}"))
        if c["loai"] in ("C", "CK") and k and c.get("nhan") != "tua" and k < len(x):
            t = s
            for m in nuoc: t = t.replace(m, "")
            co = " ".join(str(v) for y in quanh for v in (y["ten"], y.get("bat"), y.get("lat"), y.get("mat"), y.get("moi"), y.get("b2"), y.get("doa"), y.get("ngoi"), *(y.get("nha") or []), *(y.get("chi") or []), y["quan"], y.get("ten_tot"), *(y.get("bien") or []), *_ly(y, pts[0]["mon"])) if v) + " Tướng Vua " + " ".join(q for y in x for q in y.get("nha", []))          # quân đứng cạnh Tướng được nhắc trước để gài chuyện
            for q in re.findall("|".join(sorted(QUAN, key=len, reverse=True)), t):
                if q not in co and not (q == "Xe" and "ra Xe" in t or "gặp Xe" in t): loi.append((1, c["id"], f"nhắc tới {q} nhưng lượt {k} không có quân ấy tham gia"))
            y = x[k - 1]
            if re.search(r"lật (?:ra|được)|lộ diện|mở được", s) and not any(z.get("lat") and z["lat"] in s for z in quanh): loi.append((2, c["id"], "nói lật quân nhưng số liệu không có"))
            if re.search(r"chiếu bí|không còn nước nào đỡ", s) and not any(z["het"] for z in quanh): loi.append((2, c["id"], "nói chiếu bí nhưng ván chưa chiếu bí"))
    for p in pts:                                                                    # bỏ sót chuyện lớn
        ke = {c["luot"] for c in ds if c["van"] == p["id"]}; lon = [y["stt"] for y in sorted(p["nuoc"], key=lambda y: -y["nang"])[:2] if y["nang"] >= 6]
        for k in lon:
            if not {k, k + 1} & ke: loi.append((1, "-", f"ván {p['id']}: bỏ sót nước quan trọng ở lượt {k}"))
        if not any(c["van"] == p["id"] and c["luot"] == len(p["nuoc"]) and c["loai"] == "C" for c in ds): loi.append((1, "-", f"ván {p['id']}: không nói kết quả"))
    return max(0, 10 - sum(l[0] for l in loi)), loi


def khong_khi(c, ten):
    """Câu chỉ tạo không khí: không nhắc quân, nước, thế cờ hay tình thế nào. Tên nhân vật có chữ Tướng, Soái, Vương không tính là nói về quân cờ."""
    s = c["cau"]
    for x in ten: s = s.replace(x, "")
    return c["loai"] in ("K", "X") and not CO.search(s.casefold())


def ke_chuyen(ds, pts, kb):
    loi = []; ten = kb.get("nhan_vat") or []; t = sum(so_tu(c["cau"]) for c in ds); mau = sum(so_tu(c["cau"]) for c in ds if khong_khi(c, ten)); giong = sum(so_tu(c["cau"]) for c in ds if c["loai"] in ("CK", "K")); tl = [round(100 * (t - mau) / t), round(100 * mau / t), round(100 * giong / t)]          # chuyên môn và diễn biến, không khí giang hồ thuần, phần nói bằng giọng giang hồ
    if tl[1] > 25: loi.append((2 if tl[1] > 40 else 1, "-", f"không khí giang hồ thuần chiếm {tl[1]} phần trăm, nên 10 tới 20: thêm diễn biến, phân tích, tâm lý"))
    if tl[2] < 15: loi.append((1, "-", f"chỉ {tl[2]} phần trăm lời mang giọng giang hồ, đang khô như biên bản"))
    if ds[0]["loai"] != "K": loi.append((1, ds[0]["id"], "câu mở đầu chưa có không khí kiếm hiệp"))
    if ds[-1]["loai"] == "C": loi.append((.5, ds[-1]["id"], "câu cuối là biên bản, chưa khép truyện"))
    cho = {}; lap = []                                                              # video dài được nhắc lại một câu tả cảnh, miễn cách nhau từ 8 phút
    for c in ds:
        if c["cau"] in cho and c["dau"] - cho[c["cau"]] < 480: lap.append(c["cau"])
        cho[c["cau"]] = c["dau"]
    loi += [(1, "-", f"câu lặp nguyên văn: {c}") for c in lap[:5]]; dai = [c for c in ds if so_tu(c["cau"]) > 34]; loi += [(.5, c["id"], f"câu dài {so_tu(c['cau'])} từ, khó đọc một hơi") for c in dai[:6]]
    for i in range(len(ds) - 2):
        d = {c["cau"].split()[0] + " " + (c["cau"].split() + ["", ""])[1] for c in ds[i:i + 3]}
        if len(d) == 1 and len(ds[i]["cau"].split()) > 3: loi.append((.25, ds[i]["id"], "ba câu liền mở đầu giống nhau"))
    cam = [(c["id"], m) for c in ds for m in re.findall(CAM, c["cau"])]; loi += [(3, i, f"dùng tên riêng của tác phẩm có bản quyền: {m}") for i, m in cam]
    if any(re.search(r"(?<!thượng )hải[\W_]*đăng", c["cau"].casefold()) for c in ds): loi.append((3, "-", "lời có tên giọng đọc"))
    if len(pts) == 1 and ten and any(sum(x in c["cau"] for c in ds) < 2 for x in ten): loi.append((1, "-", "một trong hai nhân vật gần như không được nhắc tới"))
    return max(0, round(10 - sum(l[0] for l in loi), 1)), loi, tl


def kich_tinh(ds, pts, kb):
    loi = []; n = {(p["id"], y["stt"]): y for p in pts for y in p["nuoc"]}; muc = {}
    for c in ds:
        if (c["van"], c["luot"]) in n and c.get("nhan") != "tua": muc[c["van"], c["luot"]] = max(muc.get((c["van"], c["luot"]), 0), c["cuong_do"])
    if len(muc) >= 4:                                                                # cường độ kể phải lên xuống theo độ nặng thật của nước đi
        a, b = [n[k]["nang"] for k in muc], list(muc.values()); hang = lambda v: [sorted(v).index(x) + sorted(v).count(x) / 2 for x in v]
        r = statistics.correlation(hang(a), hang(b)) if len(set(b)) > 1 else 0
        if r < .45: loi.append((1.5 if r < .25 else .75, "-", f"cường độ kể chưa bám diễn biến, tương quan {r:.2f}"))
    dinh = max(n, key=lambda k: n[k]["nang"]) if n else None
    if dinh and dinh in muc and muc[dinh] < 3: loi.append((1, "-", f"nước nặng nhất (lượt {dinh[1]}) kể nhẹ quá"))
    do = [so_tu(c["cau"]) for c in ds]
    if len(do) > 5 and statistics.pstdev(do) < 3: loi.append((1, "-", "câu nào cũng dài như nhau, nhịp đều đều"))
    ch = sum(any(t in c["cau"] for t in ten_chieu()) for c in ds); tu = sum(do)
    if ch > tu / (35 if kb["ti_le_dat"][1] < 45 else 25) + 1: loi.append((1, "-", f"gọi tên chiêu {ch} lần trong {tu} từ, hơi dày"))
    if tu > 150 and not ch: loi.append((.5, "-", "cả tập không có tên chiêu nào"))
    k = [c["loai"][-1] if c["loai"] != "CK" else "m" for c in ds]; day = max((len(m) for m in re.findall("K+", "".join(k))), default=0)
    if day > (3 if kb["ti_le_dat"][1] < 45 else 5): loi.append((.5, "-", f"{day} câu kiếm hiệp liền nhau, người xem mất dấu ván cờ"))
    cc = max((len(m) for m in re.findall("C+", "".join(k))), default=0)
    if cc > 7: loi.append((.5, "-", f"{cc} câu chuyên môn liền nhau, dễ khô"))
    return max(0, round(10 - sum(l[0] for l in loi), 1)), loi


def trung(ds, kb, so):
    """Độ trùng với từng tập trong sổ, sau khi bỏ tên người, tên nước đi và con số. Trả (cao nhất, tập giống nhất, số câu trùng nguyên văn)."""
    ta = bam4(" . ".join(chuan(c["cau"], kb.get("nhan_vat") or ["\0"]) for c in ds)); cao, ai, nguyen = 0, None, 0; cau = {bam(c["cau"]) for c in ds if so_tu(c["cau"]) > 5}
    for r in so:
        if r["khoa"] == khoa(kb): continue
        kia = {tuple(x) for x in r["bon"]}; j = len(ta & kia) / max(1, min(len(ta), len(kia))); nguyen = max(nguyen, len(cau & set(r["cau"])))
        if j > cao: cao, ai = j, r["khoa"]
    return round(cao, 3), ai, nguyen, ta, cau


khoa = lambda kb: f"{'+'.join(kb['van'])}|{kb['kieu']}|{kb['hat']}"


def cham(thu_muc, pts, so_tep=None, ghi=False):
    o = Path(thu_muc); kb = json.loads((o / "kich-ban.json").read_text("utf-8")); ds = kb["cau"]; loi_txt = [x.partition("|")[2].strip() for x in (o / "loi-binh.txt").read_text("utf-8").splitlines() if x.strip()]
    if len(loi_txt) == len(ds):
        for c, t in zip(ds, loi_txt): c["cau"] = t
    else: sys.exit("loi-binh.txt khác số dòng với kich-ban.json; thêm bớt dòng thì sửa ban-thao.txt rồi chạy soan.py")
    so = [json.loads(x) for x in Path(so_tep).read_text("utf-8").splitlines()] if so_tep and Path(so_tep).exists() else []
    a, la = chuyen_mon(ds, pts); b, lb, tl = ke_chuyen(ds, pts, kb); c, lc = kich_tinh(ds, pts, kb); d, ai, ng, ta, cau = trung(ds, kb, so); han = TRUNG_TOI_DA[kb["kieu"]]
    tb = round((a + b + c) / 3, 1); nm = nhac_may.cong([x["cau"] for x in ds], kb["kieu"]); dat = nm["dat"] and tb >= NGUONG["binh_luan"] and a >= NGUONG["chuyen_mon"] and b >= NGUONG["ke_chuyen"] and c >= NGUONG["kich_tinh"] and d <= han
    r = {"dat": dat, "cham_boi": "máy, theo quy tắc trong references/qa.md", "chuyen_mon": a, "ke_chuyen": b, "kich_tinh": c, "binh_luan": tb, "nhac_may": nm, "ti_le": tl, "trung_cao_nhat": d, "trung_voi": ai, "trung_toi_da": han, "cau_trung_nguyen_van": ng, "giay": kb["giay"], "so_cau": len(ds), "loi": [{"tru": x, "cau": i, "ly_do": l} for x, i, l in la + lb + lc + ([(0, "-", f"nhắc máy {nm['so_doan']} câu, mức cho phép {nm['gioi_han']}")] if not nm["dat"] else [])]}
    (o / "qa.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", "utf-8")
    if ghi and dat and so_tep:
        so = [x for x in so if x["khoa"] != khoa(kb)] + [{"khoa": khoa(kb), "mau": sorted({x["mau"] for x in ds}), "cau": sorted(cau), "bon": sorted(ta)}]; Path(so_tep).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in so), "utf-8")
    return r


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tap"); p.add_argument("--pt", nargs="+", required=True); p.add_argument("--so"); p.add_argument("--ghi-so", action="store_true"); a = p.parse_args()
    r = cham(a.tap, [json.loads(Path(x).read_text("utf-8")) for x in a.pt], a.so, a.ghi_so)
    print(f"{'ĐẠT' if r['dat'] else 'CHƯA ĐẠT'}: bình luận {r['binh_luan']}/10, nhắc máy {r['nhac_may']['so_doan']}/{r['nhac_may']['gioi_han']}, chuyên môn {r['chuyen_mon']}/10, kể chuyện {r['ke_chuyen']}/10, kịch tính {r['kich_tinh']}/10, trùng {100 * r['trung_cao_nhat']:.0f} phần trăm"); [print(f"  -{x['tru']} {x['cau']}: {x['ly_do']}") for x in r["loi"]]; sys.exit(not r["dat"])
