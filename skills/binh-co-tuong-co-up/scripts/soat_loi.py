#!/usr/bin/env python3
"""Soát giọng một kịch bản bình cờ: nhịp nói, độ lặp, mỹ từ, tên vay mượn, giai thoại thiếu nguồn.

  python3 soat_loi.py kich-ban.txt [--kieu shorts|dai] [--ten-that "Lại Lý Huynh,Doãn Thăng"] [--json]

Kịch bản: mỗi dòng 'lượt|loại|vai|câu|chỉ dẫn' (C chuyên môn, CK nước đi kể giọng giang hồ, K kiếm hiệp, X cảm xúc).
Chỉ soát cách nói. Đúng sai của nước đi do studio của kythu hoặc cham_qa.py của skill wuxia-chess-commentator soát.
Thoát mã 1 nếu còn lỗi phải sửa (SỬA). Dòng XEM LẠI là gợi ý, người viết tự quyết."""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

NOI, NGHI = 255, .42          # tiếng mỗi phút lúc đang nói, giây nghỉ sau mỗi câu: đo trên 10 video kythu, 01/01/2027
DAY = {"shorts": (180, 245), "dai": (135, 185)}          # tiếng mỗi phút tính cả lúc im. 13 video dài tham khảo: 137 tới 166
MY_TU = ["cực kỳ", "vô cùng", "kinh thiên động địa", "thần sầu quỷ khốc", "long trời lở đất", "tuyệt luân", "khủng khiếp", "kinh hoàng", "siêu phàm", "đỉnh cao", "kinh tâm động phách", "ảo diệu", "xuất thần", "tuyệt đỉnh", "hết sức", "cao siêu"]
VAY = ["Kim Dung", "Cổ Long", "Lục Mạch", "Lăng Ba", "Giáng Long", "Đả Cẩu", "Cửu Âm", "Cửu Dương", "Độc Cô", "Quỳ Hoa", "Nhất Dương Chỉ", "Càn Khôn Đại Na Di", "Thiên Ngoại Phi Tiên", "Tiểu Lý Phi Đao", "Hấp Tinh", "Bắc Minh", "Tinh Túc", "Đoàn Dự", "Kiều Phong", "Quách Tĩnh", "Lệnh Hồ", "Dương Quá", "Vô Kỵ", "Đông Phương Bất Bại", "Hoa Sơn", "Võ Đang", "Thiếu Lâm", "Cái Bang", "Nga Mi", "Ỷ Thiên", "Đồ Long"]
QUEN = ["song kiếm hợp bích", "thiên hạ đệ nhất kiếm", "hoa sơn luận kiếm"]          # thành ngữ người nghe gắn ngay với truyện cũ
DON = ["tương truyền", "giai thoại", "kể rằng", "nghe nói", "người ta nói", "chuyện kể", "đồn rằng", "chứng kiến năm đó", "hồi ký"]
TOI = ["gian lận", "dàn xếp", "bán độ", "nhường ván", "dùng phần mềm", "dùng software"]
THAN = ["mồ hôi", "sắc mặt", "gương mặt", "tay run", "run rẩy", "toát", "tim đập", "mắt hoa", "nghiến răng", "thở dốc", "tái mét", "gục", "choáng"]
tieng = lambda s: len(re.findall(r"\w+", s))


def doc(tep):
    ds, dau, ghi = [], {}, []
    for so, d in enumerate(Path(tep).read_text("utf-8-sig").splitlines(), 1):
        d = d.strip()
        if not d: continue
        if d[0] == "#": ghi.append(d); continue
        if d[0] == "@": k, _, v = d[1:].partition(":"); dau[k.strip()] = v.strip(); continue
        p = [x.strip() for x in d.split("|")]
        if len(p) < 4 or not p[0].isdigit(): raise SystemExit(f"dòng {so} sai dạng 'lượt|loại|vai|câu|chỉ dẫn': {d}")
        cd = p[4] if len(p) > 4 else ""; cho = re.search(r"cho=([\d.]+)", cd); ten = re.search(r"ten=(\S+)", cd)
        ds.append({"dong": so, "luot": int(p[0]), "loai": p[1], "vai": p[2], "cau": p[3].replace("^", ""), "cho": float(cho[1]) if cho else 0, "bien": "bien=" in cd, "ten": ten[1].replace("_", " ") if ten else None})
    if not ds: raise SystemExit("kịch bản rỗng")
    return ds, dau, ghi


def soat(ds, ghi, kieu=None, that=()):
    sua, xem = [], []; t = [tieng(c["cau"]) for c in ds]; tong = sum(t); giay = tong / NOI * 60 + NGHI * len(ds) + sum(c["cho"] for c in ds) + 1.5
    kieu = kieu or ("shorts" if giay < 200 else "dai"); phut = giay / 60; day = tong / phut; a, b = DAY[kieu]; kh = sum(n for c, n in zip(ds, t) if c["loai"] in ("K", "CK")) / tong
    o = lambda c: f"dòng {c['dong']}"
    if day > b: xem.append(f"nói dày {day:.0f} tiếng mỗi phút, nên từ {a} tới {b}: bớt khoảng {round((day - b) * phut)} tiếng hoặc thêm 'cho=' để bàn cờ tự nói")
    if kh < .7: xem.append(f"chất kiếm hiệp {kh:.0%}, chuẩn kênh là từ 70%: đổi câu C khô thành CK, đừng chèn thêm câu suông")
    for c, n in zip(ds, t):
        s = c["cau"]; f = s.casefold()
        for v in VAY:
            if v.casefold() in (f + " " + (c["ten"] or "").casefold()): sua.append(f"{o(c)}: tên vay mượn '{v}'")
        for v in QUEN:
            if v in f: xem.append(f"{o(c)}: '{v}' khiến người nghe nhớ tới truyện cũ, nên thay bằng tên tự đặt")
        for v in TOI:
            if v in f: sua.append(f"{o(c)}: '{v}' là lời buộc tội, bỏ đi hoặc dẫn đúng quyết định chính thức ở dòng '# nguồn:'") if not any("nguồn:" in g.casefold() for g in ghi) else xem.append(f"{o(c)}: có '{v}', đọc lại cho đúng nguyên văn quyết định")
        for v in DON:
            if v in f and not any("nguồn:" in g.casefold() for g in ghi): sua.append(f"{o(c)}: '{v}' mà kịch bản chưa có dòng '# nguồn:'")
        if that and any(x.casefold() in f for x in that) and any(v in f for v in THAN): sua.append(f"{o(c)}: tả nét mặt, cơ thể người thật. Gán cho Hồng Soái, Hắc Tướng hoặc có nguồn")
        for cau in re.split(r"[.!?…]+", s):
            if tieng(cau) > 30: xem.append(f"{o(c)}: câu {tieng(cau)} tiếng không nghỉ, cắt làm hai")
    chuoi = 0
    for c in ds:
        chuoi = chuoi + 1 if c["vai"] == "cao" else 0
        if chuoi == 4: xem.append(f"{o(c)}: bốn câu cao trào liền nhau, chèn một câu hạ giọng")
    nhu = [c for c in ds if re.search(r"\b(như|tựa|khác nào|chẳng khác)\b", c["cau"].casefold())]; muc = max(1, round(phut * 1.2))
    if len(nhu) > muc: xem.append(f"{len(nhu)} câu ví von, nên tối đa {muc}: " + ", ".join(o(c) for c in nhu[:8]))
    het = Counter(m for c in ds for m in MY_TU if m in c["cau"].casefold()); toi = max(1, tong // 150)
    if sum(het.values()) > toi: xem.append(f"{sum(het.values())} mỹ từ rỗng, nên tối đa {toi}: " + ", ".join(f"{k} x{v}" for k, v in het.most_common(6)))
    ten = [c["ten"] for c in ds if c["ten"]]
    for k, v in Counter(ten).items():
        if v > 1: xem.append(f"tên chiêu '{k}' dùng {v} lần")
    if len(ten) > max(3, tong // 35): xem.append(f"{len(ten)} tên chiêu, dày quá")
    for k in (k for k in ten if len(k.split()) > 6): xem.append(f"tên chiêu '{k}' dài quá 6 tiếng, bảng hiện không đẹp")
    g4 = Counter(tuple(w[i:i + 4]) for c in ds for w in [re.findall(r"\w+", c["cau"].casefold())] for i in range(len(w) - 3))
    lap = [" ".join(k) for k, v in g4.items() if v > (2 if kieu == "dai" else 1)]
    if lap: xem.append("cụm lặp lại: " + "; ".join(lap[:6]))
    dau3 = Counter(" ".join(c["cau"].casefold().split()[:2]) for c in ds); hay = [(k, v) for k, v in dau3.items() if v > max(2, len(ds) // 12)]
    if hay: xem.append("nhiều câu mở đầu giống nhau: " + ", ".join(f"'{k}' x{v}" for k, v in hay[:5]))
    if kieu == "shorts" and t[0] > 16: xem.append(f"câu mở {t[0]} tiếng, Shorts nên dưới 16 để vào việc trong ba giây")
    if not any("?" in c["cau"] for c in ds): xem.append("cả bài không có câu hỏi nào dành cho người xem")
    if kieu == "dai":
        nut = [c for c in ds if c["bien"] or re.search(r"\b(nếu|giả như|giả sử)\b", c["cau"].casefold())]
        if not 710 <= giay <= 3590: xem.append(f"ước {giay / 60:.1f} phút. Phim dài của kênh kể trọn một ván, 12 tới 40 phút, ván quá dài tới 60 phút. Đang soát một đoạn thì bỏ qua dòng này")
        if len(nut) < 3: xem.append(f"mới {len(nut)} chỗ rẽ 'nếu', phim dài nên có 5 tới 12 để người xem hiểu vì sao không đi nước khác")
    return {"kieu": kieu, "cau": len(ds), "tieng": tong, "giay_uoc": round(giay, 1), "tieng_moi_phut": round(day), "kiem_hiep": round(kh, 2), "ten_chieu": len(ten), "vi_von": len(nhu), "my_tu": sum(het.values()), "sua": sua, "xem_lai": xem}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tep"); p.add_argument("--kieu", choices=["shorts", "dai"]); p.add_argument("--ten-that", default=""); p.add_argument("--json", action="store_true"); x = p.parse_args()
    ds, _, ghi = doc(x.tep); k = soat(ds, ghi, x.kieu, [v.strip() for v in x.ten_that.split(",") if v.strip()])
    if x.json: print(json.dumps(k, ensure_ascii=False, indent=1))
    else:
        print(f"{k['cau']} câu, {k['tieng']} tiếng, ước {k['giay_uoc']} giây, {k['tieng_moi_phut']} tiếng mỗi phút, kiếm hiệp {k['kiem_hiep']:.0%}, {k['ten_chieu']} tên chiêu, {k['vi_von']} ví von")
        for s in k["sua"]: print("SỬA      ", s)
        for s in k["xem_lai"]: print("XEM LẠI  ", s)
        if not k["sua"] and not k["xem_lai"]: print("Sạch")
    sys.exit(bool(k["sua"]))


if __name__ == "__main__": main()
