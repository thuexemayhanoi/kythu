#!/usr/bin/env python3
"""Viết lời bình kiếm hiệp từ phan-tich.json. Mọi dữ kiện lấy từ file phân tích, nên không có nước đi nào bị bịa.

  python3 binh_luan.py ra/phan-tich.json -o ra/tap-1 --kieu shorts --giay 45
  python3 binh_luan.py a.json b.json c.json -o ra/tap-2 --kieu dai --giay 1200 --ten "Hồng Soái,Hắc Tướng"

Ra trong thư mục -o: loi-binh.txt (vai|câu, cho giong/doc.py), kich-ban.json, phu-de.srt, timeline.json, loi-binh.md, chuong.txt (mốc hồi cho YouTube),
cotuong-script.txt (lượt|câu), covua-script.json (ply, beat). Mốc giây lúc này là ước tính; có tiếng thật thì chạy dong_bo.py."""
import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent)); import chuyen_gia as cg  # noqa: E402
GOC = Path(__file__).resolve().parents[1]; KHO = GOC / "kho"
TI_LE = {"mac-dinh": (80, 15, 5), "kythu": (80, 15, 5), "phan-tich": (85, 10, 5)}      # chuyên môn gồm cả nước đi kể bằng giọng kiếm hiệp, không khí giang hồ thuần, cảm xúc. Chủ kênh chốt 01/01/2027: chuyên môn, diễn biến, tâm lý 80 tới 90, kiếm hiệp 10 tới 20
GOC_LOAI = {"C": "C", "CK": "C", "K": "K", "X": "X"}
CAU_HINH = json.loads((GOC / "assets/dao-dien.json").read_text("utf-8"))
SU_KIEN = {  # nhãn: (nhóm mẫu câu, thế chiêu, nhóm tả giao đấu, nhóm tình huống, nhóm cảm xúc, cường độ)
    "het": ("het", "het", "het", None, "het", 3), "ngoat": ("ngoat", "phan", "phan", None, "phan", 3), "bay": ("bay", "bay", "bay", "phuc-kich", "bay", 3), "thi": ("thi", "thi", "thi", "cao-trao", "thi", 3),
    "phan": ("phan", "phan", "phan", "phan-cong", "phan", 3), "sai": ("sai", "sai", "sai", None, "sai", 2), "lat-manh": ("lat-manh", "manh", "manh", None, "manh", 3), "chieu": ("chieu", "chieu", "chieu", None, "chieu", 2),
    "vot": ("vot", "phan", "phan", None, "phan", 3), "sut": ("sut", "sai", "sai", None, "sai", 3), "bat-lon": ("bat", "bat", "bat", "cao-trao", "bat", 3), "bat-up": ("bat-up", "bat", "bat", None, "bat", 2), "bat": ("bat", "bat", "bat", None, "bat", 2), "doi": ("doi", "hop", "doi", None, "doi", 2), "hay": ("hay", "tien", "tien", None, "tien", 2), "doa": ("doa", "tien", "tien", None, "tien", 1),
    "thoat": ("thoat", "thu", "thu", None, "thu", 1), "lat": ("lat", "trien", "trien", None, "trien", 1), "lat-yeu": ("lat-yeu", None, "yeu", None, "yeu", 1), "khai": ("khai", "khai", "khai", None, "khai", 1), "di": ("di", "trien", "trien", None, "trien", 1)}
THU_TU = ["het", "ngoat", "thi", "bay", "phan", "sai", "vot", "sut", "lat-manh", "bat-lon", "chieu", "bat-up", "bat", "doi", "hay", "lat", "lat-yeu", "thoat", "doa"]
so_tu = lambda s: len(s.split())
bam = lambda s: hashlib.sha256(s.encode()).hexdigest()[:12]


def dong(tep): return [[y.strip() for y in x.split("|")] for x in (KHO / tep).read_text("utf-8").splitlines() if x.strip() and x[0] != "#"]


class ThuVien:
    """Chọn câu: đúng tình huống, đủ dữ kiện, ít dùng nhất trong ván này và trong các tập trước."""
    def __init__(s, r, da_dung=()):
        s.r, s.dem = r, Counter(da_dung); s.mau, s.giao, s.tinh, s.cam, s.noi, s.chieu, s.hoi, s.kiem = (defaultdict(list) for _ in range(8)); s.thu_tu, s.cuoi = 0, {}
        for a, c in dong("mau-cau.txt"): s.mau[a].append(c)
        for a, c in dong("noi.txt"): s.noi[a].append(c)
        for a, c in dong("mau-kiem.txt"): s.kiem[a].append(c)
        for a, c in dong("tinh-huong.txt"): s.tinh[a].append(c)
        for a, c in dong("hoi.txt"): s.hoi[a].append(c)
        for a, c in dong("cam-xuc.txt"): s.cam[a].append(c)
        for m, a, c in dong("giao-dau.txt"): s.giao[a].append((int(m), c))
        for h, a, c in dong("chieu-thuc.txt"):
            for x in c.split(";"): s.chieu[a].append((h, x.strip()))
        s.khung = defaultdict(list); [s.khung[a].append(c) for a, c in dong("khung-chieu.txt")]; s.moket = dong("mo-ket.txt"); s.cg = cg.kho(); s.trong_van = Counter(); s.nen = {}; s.da_noi_luat = set()

    def lay(s, ds, du=None, toi_da=None):
        """Chọn một câu còn dùng được rồi điền dữ kiện. Trả (câu, khóa câu mẫu) hoặc None."""
        du = {**s.nen, **(du or {})}; ok = [c for c in ds if all(du.get(k) not in (None, "", []) for k in re.findall(r"\{(\w+)\}", c)) and (bam(c) not in s.cuoi or s.thu_tu - s.cuoi[bam(c)] >= (180 if toi_da or "{" not in c else 6))]
        if not ok and not toi_da: ok = [c for c in ds if "{" in c and all(du.get(k) not in (None, "", []) for k in re.findall(r"\{(\w+)\}", c))]
        if not ok: return None
        moi = [c for c in ok if s.thu_tu - s.cuoi.get(c.format(**du), -999) >= 180]; ok = moi or ok      # cùng một câu đã điền xong cũng không nói lại sớm
        it = min((s.trong_van[bam(c)] * 5 + s.dem[bam(c)]) for c in ok); c = s.r.choice([c for c in ok if s.trong_van[bam(c)] * 5 + s.dem[bam(c)] == it]); s.trong_van[bam(c)] += 1; s.thu_tu += 1; s.cuoi[bam(c)] = s.thu_tu
        t = c.format(**du); s.cuoi[t] = s.thu_tu; return t[0].upper() + t[1:], bam(c)

    def ten_chieu(s, the, he):
        ds = [x for x in s.chieu[the] if s.trong_van[bam(x[1])] == 0 and s.dem[bam(x[1])] == 0] or [x for x in s.chieu[the] if s.trong_van[bam(x[1])] == 0]
        ds = [x for x in ds if x[0] in he] or ds
        if not ds: return None
        x = s.r.choice(ds)[1]; s.trong_van[bam(x)] += 1; return x


class Van:
    """Viết lời cho một ván."""
    def __init__(s, pt, kho, ten, mon_phai, so_hoi):
        s.pt, s.k, s.ten, s.he = pt, kho, ten, mon_phai; kho.nen = {"T": "Vua" if pt["mon"] in ("co-vua", "shogi") else "Tướng"}; s.nho = {}; s.n = pt["nuoc"]; s.ra, s.chieu_cuoi, s.hoi_nay, s.so_hoi = [], -9, None, so_hoi; s.co_diem = any(x.get("wr1") is not None for x in s.n)

    def them(s, loai, cau, stt, vai, cd, goc=None, nhan=None):
        if cau: s.ra.append({"loai": loai, "cau": cau[0], "mau": cau[1], "luot": stt, "vai": vai, "cuong_do": cd, "nhan": nhan, "van": s.pt["id"]}); return so_tu(cau[0])
        return 0

    def du(s, x):
        """Dữ kiện để điền vào mẫu câu của một nước."""
        pc = lambda p: None if p is None else max(1, min(99, round(p * 100))); A, B = s.ten[x["ben"]], s.ten[1 - x["ben"]]; w = x.get("wr1"); U = None if w is None else s.ten[0 if w >= .5 else 1]; b = x.get("bien") or []
        t = {"A": A, "B": B, "n": x["ten"], "q": x.get("lat") or x["quan"], "b": x.get("bat"), "b2": x.get("b2"), "l": x.get("lat"), "xs": x.get("xs"), "hp": x["hp"] or None, "tn": x.get("ten_tot") if x.get("tot") != x["m"] else None, "nt": x.get("ten_dap"), "muc": x.get("doa"), "mat": x.get("mat"),
             "bien": ", rồi ".join(b[1:3] if x.get("tot") == x["m"] else b[:3]) or None if len(b) > 1 else None, "U": U, "p": None if w is None else pc(max(w, 1 - w)), "p0": pc(x.get("p0")), "p1": pc(x.get("p1")), "con": sum(x["con"]), "k": x["so_cach"], "vc": s.luc_luong(x), "be": x.get("be")}
        if "bay" in x["nhan"]: t["b"] = x["moi"]
        if x.get("be"): t |= {"up": x["be"]["up"] or None, "xe": x["be"]["xe"] or None, "_A": A}
        return t

    def luc_luong(s, x):
        a, b = x["con"]; D, E = s.ten
        if s.pt["mon"] in ("othello",): return f"{D} có {a} quân, {E} có {b} quân"
        return f"hai bên bằng nhau, mỗi bên {a} quân" if a == b else f"{D if a > b else E} nhiều hơn {abs(a - b)} quân"

    def chinh(s, x):
        """Nhãn chính của nước này."""
        for t in THU_TU:
            if t in x["nhan"]:
                if t == "thoat" and x["chieu"]: continue
                return t
        return "khai" if x["stt"] <= 10 and not x.get("bat") else "di"

    def mot_nuoc(s, x, cho, can):
        """Viết phần lời cho một nước. cho: số từ được dùng. can(loai): mức đang thiếu của từng loại câu."""
        t = s.chinh(x); mau, the, gd, th, cx, cd = SU_KIEN[t]; d = s.du(x); stt = x["stt"]; dung = 0; cao = cd == 3
        if t == "ngoat":                                     # bước ngoặt có ba kiểu: tự hỏng, lật được quân, hoặc đánh hay
            if x.get("lat") and x["p1"] > x["p0"]: the, gd, cx = ("manh", "manh", "manh") if x["ma_lat"] in "RCN" else ("trien", "tien", "tien")
            elif x["p1"] < x["p0"]: the, gd, cx = ("sai", "sai", "sai") if not x.get("lat") else (None, "yeu", "yeu")
        if t == "chieu" and (x["hp"] <= 2 or stt > .8 * len(s.n)): cao, cd, th = True, 3, "cao-trao"
        if t == "thoat" and x["so_cach"] <= 2 and (x.get("p1") or .5) > .3: th = "thoat-hiem"; cd = 2
        if t == "sai" and (x["p0"] - x["p1"]) >= .3: cd, cao = 3, True
        ds = s.k.mau[mau] or s.k.noi[mau]; dau_nuoc = len(s.ra)
        if t == "khai":
            dau = stt <= 2; ds = [c for c in ds if dau == any(k in c for k in ("Nước đầu tiên", "mở màn", "chọn {n} để"))] if dau else [c for c in ds if not any(k in c for k in ("Nước đầu tiên", "mở màn"))]
            if x["quan"].startswith("Tốt"): ds = [c for c in ds if "{q}" not in c] or ds
            if stt < 8: ds = [c for c in ds if "về cuối" not in c]
        if t == "thi" and x["mat"] == x["quan"]: ds = [c for c in ds if "{q}" not in c]
        if t == "lat-manh" and x["ma_lat"] != "R": ds = [c for c in ds if "nặng ký" not in c]
        kh = s.k.lay(s.k.kiem[mau], d) if cd >= 2 or len(s.ra) % 2 == 0 else None      # nước nặng nào cũng kể bằng giọng giang hồ, nước thường thì xen kẽ: vẫn đủ dữ kiện cờ mà không khô
        dung += s.them("CK", kh, stt, "cao" if cao else "ke", cd, nhan=t) if kh else s.them("C", s.k.lay(ds, d) or s.k.lay(s.k.mau["di"], d), stt, "phan" if not cao else "cao", cd, nhan=t); cau = s.ra[-1]["cau"]
        # dữ kiện bắt buộc: bắt quân, lật quân, chiếu mà câu chính chưa nói
        if x.get("bat") and t not in ("bat", "bat-lon", "bat-up", "doi", "bay") and not re.search(rf"(bắt|hạ|lấy|ăn)[^,.]*{x['bat']}", cau): dung += s.them("C", s.k.lay(s.k.noi["phu-bat-up" if x.get("bat_up") else "phu-bat"], d | {"b": x["bat"]}), stt, "phan", cd)
        if x.get("lat") and not t.startswith("lat"): dung += s.them("C", s.k.lay(s.k.noi["phu-lat"], d), stt, "phan", cd)
        if x["chieu"] and t not in ("chieu", "het"): dung += s.them("C", s.k.lay(s.k.noi["phu-chieu"], d), stt, "phan", cd)
        if t == "ngoat" and d.get("tn") and "sai" in x["nhan"]: dung += s.them("C", s.k.lay([c for c in s.k.mau["sai"] if "{tn}" in c and "{n}" not in c], d), stt, "phan", 2)
        if cd == 3 and dung < cho * 1.6: dung += s.them("K", s.kiem(x, d, the, gd, th, cd), stt, "cao", cd)
        thu = {"C": 0, "K": 0, "X": 0}; tran = {"C": 4 if cd == 3 else 3, "K": 2 + 3 * (s.tl[1] >= 50), "X": 1}
        while dung < cho:
            loai = max((l for l in "CKX" if thu[l] < tran[l]), key=can, default=None)
            if loai is None: break
            thu[loai] += 1; truoc = len(s.ra)
            if loai == "C":
                dung += s.them("C", s.phan_them(x, d, t), stt, "phan", min(cd, 2)); s.ra[-1].update({"them": 1} if len(s.ra) > truoc else {})
            elif loai == "K": dung += s.them("K", s.kiem(x, d, the, gd, th, cd), stt, "cao" if cao else "ke", cd)
            else: dung += s.them("X", s.k.lay(s.k.cam[cx] or s.k.cam["chung"], toi_da=1) or s.k.lay(s.k.cam["chung"], toi_da=1), stt, "ke", cd)
            if len(s.ra) == truoc: thu[loai] = 9
        khoi = s.ra[dau_nuoc:]; goc = [c for c in khoi if c["loai"] in ("C", "CK") and not c.get("them")]; them, k, xx = ([c for c in khoi if c["loai"] == l and (l != "C" or c.get("them"))] for l in "CKX")
        xen = []                                             # chuyện chính trước, rồi xen phân tích với kiếm hiệp, cảm thán để cuối
        if len(them) > len(k): xen.append(them.pop(0))
        while k or them: xen += ([k.pop(0)] if k else []) + ([them.pop(0)] if them else [])
        s.ra[dau_nuoc:] = goc + xen + xx; return dung

    def phan_them(s, x, d, t):
        """Câu phân tích bổ sung. Mỗi điều chỉ nói một lần trong một nước, và chỉ nhắc lại con số khi nó đã đổi."""
        stt, noi, A = x["stt"], s.k.noi, d["A"]; xa = lambda k, n: stt - s.nho.get(k, (-99,))[0] >= n; ds = []
        if x["hp"] and x["hp"] <= 5 and "{hp}" not in s.ra[-1]["cau"] and str(x["hp"]) not in s.ra[-1]["cau"].split(): ds.append(("it", s.k.mau["it"], d))
        if d["p"] and stt < len(s.n):
            cu = s.nho.get("p"); muc = cg.muc(x["wr1"]); lys = cg.ly_do(x["the"], s.pt["mon"], 0 if x["wr1"] >= .5 else 1) if x.get("the") and s.pt["mon"] in cg.MAU else []; dl = d | {"V": s.ten[1 if x["wr1"] >= .5 else 0], "ly": lys[0] if lys else None}
            if (cu is None or cu[2] != d["U"] or abs(cu[1] - d["p"]) >= 6 or stt - cu[0] >= 14): ds.append(("p", [c for c in s.k.cg[muc] if "{ly}" in c] if lys and muc != "can" else s.k.cg[muc] + (noi["chac"] if muc == "thang-chac" else s.k.mau["the" if muc != "can" else "can"]), dl))          # có lý do nhìn thấy trên bàn thì phải nói lý do
        if x.get("ngoi"): ds.insert(0, ("ngoi", noi["ngoi"], d | {"ngoi": x["ngoi"]}))
        if x["hp"] <= 2 and len(x.get("nha", [])) >= 2: ds.insert(0, ("nha", noi["nha"], d | {"nha": ", ".join(x["nha"])}))
        if x["chuoi"] >= 2: ds.append(("chuoi", noi["chuoi"], d | {"k": x["chuoi"]}))
        if d.get("bien") and x.get("tot") and xa("bien", 3): ds.append(("bien", s.k.mau["bien"], d))
        if d.get("tn") and "sai" not in x["nhan"] and not x.get("lat") and x.get("p0") is not None and x["p0"] - x["p1"] <= .06 and xa("gan", 4): ds.append(("gan", noi["gan"], d))
        if x.get("yen", 0) >= 6: ds.append(("lau", noi["lau"], {"k": x["yen"]}))
        if x.get("doa") and t != "doa": ds.append(("doa", [m for m in s.k.mau["doa"] if "{n}" not in m], d))
        if x["ra_tay"] >= 3 and s.pt["mon"] not in ("othello", "co-vay") and xa("ra-tay", 5): ds.append(("ra-tay", noi["ra-tay"], d | {"k": x["ra_tay"]}))
        if x.get("bat") and xa("vc", 6): ds.append(("vc", s.k.mau["vc"], d))
        if x.get("be") and x["be"]["up"] >= 3 and xa("be", 6): ds.append(("be", noi["be"], d | {"A": d["B"]}))
        if sum(x["con"]) <= 12 and s.pt["mon"] not in ("othello", "co-vay") and xa("tan", 40): ds.append(("tan", s.k.mau["tan"], d))
        if xa("con", 12): ds.append(("con", noi["con"], {"D": s.ten[0], "E": s.ten[1], "cD": x["con"][0], "cE": x["con"][1]}))
        for k, mau, du in ds:
            if s.nho.get(k, (0,))[0] == stt: continue
            c = s.k.lay(mau, du)
            if c: s.nho[k] = (stt, d["p"], d["U"]); return c
        return None

    def kiem(s, x, d, the, gd, th, cd):
        """Câu kiếm hiệp: tên chiêu, tình huống hoặc tả giao đấu. Tên chiêu cách nhau ít nhất 4 nước để khỏi nhàm."""
        cach = []
        if the and x["stt"] - s.chieu_cuoi >= (4 if s.tl[1] < 45 else 2) and cd >= 2: cach.append("chieu")
        if th: cach.append("tinh")
        cach.append("giao"); s.k.r.shuffle(cach)
        for c in sorted(cach, key=lambda c: c == "giao"):
            if c == "chieu":
                ten = s.k.ten_chieu(the, s.he[x["ben"]]); r = ten and s.k.lay(s.k.khung["sai" if the == "sai" else "danh"], {"A": d["A"], "B": d["B"], "c": ten})
                if r: s.chieu_cuoi = x["stt"]; return r
            elif c == "tinh": r = s.k.lay(s.k.tinh[th], {"A": d["A"], "B": d["B"]}, 1)
            else: ds = s.k.giao[gd]; gan = [c for m, c in ds if abs(m - cd) <= 1]; r = s.k.lay(gan or [c for _, c in ds], toi_da=1)
            if r: return r
        gan = {"het": "chieu", "manh": "tien", "yeu": "thu", "phan": "hop", "thi": "hop", "bay": "hop", "sai": "bay", "doi": "bat", "bat": "tien", "chieu": "tien", "khai": "trien", "trien": "thu", "thu": "trien", "tien": "trien"}.get(gd)
        return s.k.lay([c for _, c in s.k.giao[gan]], toi_da=1) if gan else None

    def mo(s, ngan, kieu):
        D, E = s.ten; pt = s.pt; t = {"D": D, "E": E, "pheD": pt["phe"][0], "pheE": pt["phe"][1], "giai": pt.get("giai")}
        s.them("K", s.k.lay([kieu[2]], t), 0, "ke", 1); s.them("C", s.k.lay(s.k.noi["ten"], t), 0, "phan", 1)
        if ngan: return
        ten_he = {"noi": "nội công", "kiem": "kiếm pháp", "chuong": "chưởng pháp", "tran": "trận pháp", "khinh": "khinh công", "tri": "đấu trí"}; mp = [x[0] for x in dong("mon-phai.txt")]
        for i in (0, 1): h = sorted(s.he[i]); s.them("K", s.k.lay(mp, {"A": s.ten[i], "h1": ten_he[h[0]], "h2": ten_he[h[1]]}, 1), 0, "ke", 1)
        if pt["mon"] not in s.k.da_noi_luat: s.them("C", s.k.lay(s.k.noi["luat-" + pt["mon"]]), 0, "phan", 1); s.k.da_noi_luat.add(pt["mon"])
        if pt.get("giai"): s.them("C", s.k.lay(s.k.noi["giai"], t), 0, "phan", 1)
        if pt.get("ghi_chu") and "DUYỆT NGUỒN" in pt["ghi_chu"]: s.them("C", ("Xin nói trước, ván này mới tìm được một nguồn ghi lại.", "nguon"), 0, "phan", 1)
        if pt.get("may_choi"): a, b = pt["may_choi"]; s.them("C", s.k.lay(s.k.noi["may-mot" if a == b else "may"], t | {"mD": a, "mE": b}), 0, "phan", 1)

    def ket(s, ngan, kieu):
        N = len(s.n); w = {"1-0": 0, "0-1": 1}.get(s.pt["kq"]); t = {"D": s.ten[0], "E": s.ten[1], "ly": s.pt["ly"], "k": N}
        if w is None: s.them("C", s.k.lay(s.k.mau["hoa"] if t["ly"] else s.k.noi["hoa-dung"], t) if s.pt["kq"] == "1/2-1/2" else ("Kỳ phổ dừng ở đây, kết quả không được ghi lại.", "khong-kq"), N, "phan", 2)
        else: t |= {"U": s.ten[w], "V": s.ten[1 - w]}; s.them("C", s.k.lay(s.k.mau["kq"] + s.k.noi["kq"] if t["ly"] else s.k.noi["kq-dung"], t), N, "phan", 2)
        if not ngan:
            xau = max((x for x in s.n if "sai" in x["nhan"] and (w is None or x["ben"] == 1 - w)), key=lambda x: x["p0"] - x["p1"], default=None)
            if xau: s.them("C", s.k.lay(s.k.noi["bai-hoc"], s.du(xau) | {"x": xau["stt"]}), N, "phan", 1)
        s.them("K", s.k.lay([kieu[3]], t), N, "ke", 2)

    def hoi(s, k):
        """Chia hồi theo giai đoạn thật của ván: khai cuộc, trung cuộc, quyết chiến (bắt đầu từ biến cố lớn cuối), tàn cuộc."""
        N, x = len(s.n), s.n[k - 1]; dau = sum(s.n[0]["con"]); gd = "khai" if k <= min(12, N // 4) else "tan" if sum(x["con"]) <= .4 * dau else "chien" if k > .75 * N or x["nang"] >= 12 else "trung"
        thu = ["khai", "trung", "chien", "tan"]
        if s.hoi_nay is not None and thu.index(gd) <= thu.index(s.hoi_nay): return
        s.hoi_nay = gd; s.so_hoi[0] += 1; so = "nhất hai ba tư năm sáu bảy tám chín mười".split() + ["mười " + y for y in "một hai ba bốn lăm sáu bảy tám chín".split()] + ["hai mươi"] + ["hai mươi " + y for y in "mốt hai ba tư lăm sáu bảy tám chín".split()] + [f"{y}" for y in range(30, 99)]
        c = s.k.lay(s.k.hoi[gd])
        if c: ten = c[0][0].lower() + c[0][1:]; s.them("K", (f"Hồi thứ {so[s.so_hoi[0] - 1]}, {ten}.", c[1]), k - 1, "ke", 1, nhan="hoi"); s.ra[-1]["hoi"] = f"Hồi {s.so_hoi[0]}: {c[0]}"

    def tua(s, a, b):
        """Tóm tắt các nước đi lướt qua từ lượt a tới b, chỉ bằng số đếm được."""
        ds = s.n[a - 1:b]; bat = [[], []]
        for x in ds:
            if x.get("bat"): bat[x["ben"]].append("một quân úp" if x.get("bat_up") else x["bat"])
        t = {"x": a, "y": b, "k": b - a + 1}
        if not any(bat): return s.them("C", s.k.lay(s.k.noi["tua-yen"], t), b, "phan", 1, nhan="tua")
        ke = lambda ds: ", ".join(f"{c} {q}" if c > 1 else q for q, c in Counter(ds).items()).replace("2 một quân úp", "hai quân úp").replace("3 một quân úp", "ba quân úp")
        t["dem"] = ", ".join(f"{s.ten[i]} bắt {ke(bat[i])}" for i in (0, 1) if bat[i]); return s.them("C", s.k.lay(s.k.noi["tua-bat"], t), b, "phan", 1, nhan="tua")


def viet(pts, tu, ti_le, kieu, ten=None, hat=1, da_dung=()):
    """Viết cả tập. tu: tổng số từ mong muốn. Trả danh sách câu; không đủ chuyện để kể thì dừng sớm chứ không độn."""
    r = random.Random(f"{hat}|" + "|".join(p["id"] for p in pts)); kho = ThuVien(r, da_dung); tl = dict(zip("CKX", ti_le)); het, ra = 0, []; ngan = kieu == "shorts"
    he = ["noi", "kiem", "chuong", "tran", "khinh", "tri"]; r.shuffle(he); phai = (set(he[:3]), set(he[3:]))                      # mỗi bên giữ một nhóm võ công suốt tập
    da_mo, so_hoi = Counter(da_dung), [0]
    for i, pt in enumerate(pts):
        nhan_vat = ten or (["Hồng Soái", "Hắc Tướng"] if pt["phe"][0] == "Đỏ" else ["Bạch Vương", "Hắc Vương"] if pt["mon"] == "co-vua" else [f"bên {x}" for x in pt["phe"]]) if (ten or not pt.get("ben")) else pt["ben"]
        v = Van(pt, kho, nhan_vat, phai, so_hoi); v.tl = ti_le; loai = "hoa" if pt["kq"] == "1/2-1/2" else "thang"; ds = [x for x in kho.moket if x[0] == loai]; it = min(da_mo[bam(x[2])] for x in ds); mk = r.choice([x for x in ds if da_mo[bam(x[2])] == it]); da_mo[bam(mk[2])] += 9
        v.mo(ngan, mk); N = len(v.n); quy = (tu - het) / (len(pts) - i) - sum(so_tu(c["cau"]) for c in v.ra) - (45 if not ngan else 28)
        nang = sorted(v.n, key=lambda x: -x["nang"]); chon, tong = set(), 0
        if ngan:                                             # Shorts: 2 tới 4 cảnh nặng nhất, mỗi cảnh đủ chỗ cho một câu kiếm hiệp
            for x in nang:
                if len(chon) >= max(2, round(quy / 34)): break
                if x["het"] or not {x["stt"] - 1, x["stt"] + 1} & chon: chon.add(x["stt"])
        else:
            chon = {1, 2, N}
            for x in nang:
                if tong >= quy: break
                chon.add(x["stt"]); tong += 44 if x["nang"] >= 6 else 32 if x["nang"] >= 3 else 18
        chon -= {x["stt"] + 1 for x in v.n if x["stt"] in chon and "doi" in x["nhan"] and v.chinh(x) == "doi" and x["stt"] < N and not v.n[x["stt"]]["het"]}      # nước bắt lại đã kể trong màn đổi quân
        tn = sum(max(1.0, v.n[k - 1]["nang"]) for k in chon); cuoi = 0; dem = Counter()
        for c in ra + v.ra: dem[GOC_LOAI[c["loai"]]] += so_tu(c["cau"])
        def can(l): t = sum(dem.values()) or 1; return tl[l] / 100 - dem[l] / t
        for k in sorted(chon):
            truoc = len(v.ra)
            if ngan and k - cuoi > 2: v.them("C", kho.lay(kho.noi["nhay"], {"x": k}, 1), k - 1, "phan", 1, nhan="tua")
            elif not ngan:
                v.hoi(k)
                if k - cuoi > 3: v.tua(cuoi + 1, k - 1)
            v.mot_nuoc(v.n[k - 1], (quy / len(chon) if ngan else quy * max(1.0, v.n[k - 1]["nang"]) / tn) if quy > 0 else 0, can); cuoi = k
            for c in v.ra[truoc:]: dem[GOC_LOAI[c["loai"]]] += so_tu(c["cau"])
        v.ket(ngan, mk); ra += v.ra; het += sum(so_tu(c["cau"]) for c in v.ra)
    return ra


# --- thời gian, đạo diễn, xuất file ---
def dat_gio(ds, tu_giay):
    """Ước lượng mốc giây theo tốc độ đọc. dong_bo.py sẽ thay bằng mốc thật của file tiếng."""
    t = 0.0
    for c in ds: c["dau"] = round(t, 2); d = max(.9, so_tu(c["cau"]) / tu_giay[c["vai"]]); c["cuoi"] = round(t + d, 2); t += d + CAU_HINH["nghi"][c["vai"]] + (.35 if c["cuong_do"] == 3 and c["loai"] == "K" else 0)
    return round(t, 2)


def dao_dien(ds, pts):
    """Gắn nước chạy trên bàn, máy quay và tiếng động cho từng câu."""
    vs = {p["id"]: p["nuoc"] for p in pts}; da = Counter(); ra = []
    for i, c in enumerate(ds):
        n = vs[c["van"]]; toi = c["luot"]; chay = [{"luot": x["stt"], "m": x["m"], "tu": x.get("tu"), "den": x["den"], "lat": x.get("lat"), "bat": x.get("bat")} for x in n[da[c["van"]]:toi]] if toi else []; da[c["van"]] = max(da[c["van"]], toi); x = n[toi - 1] if toi else None
        nhan = c["nhan"] or ("mo" if not toi else "ket" if toi == len(n) and c["loai"] == "K" else None); cd = CAU_HINH["su_kien"].get(nhan or "", {}); may = dict(cd.get("may_quay") or CAU_HINH["may_quay_mac_dinh"][str(c["cuong_do"])])
        if x and may.get("nham") == "den": may["o"] = x["den"]
        if x and may.get("nham") == "tuong": may["o"] = "tuong-" + ("sau" if x["ben"] == 0 else "truoc")
        tieng = [{"ten": s["ten"], "luc": round(c["dau"] + s.get("tre", 0), 2), "db": s.get("db", -16)} for s in cd.get("tieng", [])]
        if chay and not cd.get("tieng"): tieng = [{"ten": "go-quan", "luc": c["dau"], "db": -15}]
        ra.append({"cau": i + 1, "van": c["van"], "dau": c["dau"], "cuoi": c["cuoi"], "luot": toi, "nuoc": chay, "nhip_nuoc": round(min(.9, max(.18, (c["cuoi"] - c["dau"]) / max(1, len(chay)))), 2) if chay else None, "cuong_do": c["cuong_do"], "may_quay": may, "tieng": tieng, "nhac": CAU_HINH["nhac"][str(c["cuong_do"])]})
    return ra


def srt(ds):
    g = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)) % 1000:03d}"; ra = []
    for c in ds:                                             # mỗi phụ đề tối đa hai dòng, cắt ở dấu phẩy khi được
        khuc, dang = [], ""
        for m in re.split(r"(?<=[,.!?]) ", c["cau"]):
            if dang and len(dang) + len(m) + 1 > 84: khuc.append(dang); dang = m
            else: dang = f"{dang} {m}".strip()
        khuc.append(dang); khuc = [y for k in khuc for y in ([k] if len(k) <= 84 else [k[:k.rfind(" ", 0, 84)], k[k.rfind(" ", 0, 84) + 1:]])]; tong = sum(map(len, khuc)); t = c["dau"]
        for k in khuc:
            d = (c["cuoi"] - c["dau"]) * len(k) / tong; giua = len(k) if len(k) <= 42 else min((i for i, h in enumerate(k) if h == " "), key=lambda i: abs(i - len(k) / 2)); ra.append(f"{len(ra) + 1}\n{g(t)} --> {g(t + d)}\n{k[:giua]}" + (f"\n{k[giua + 1:]}" if giua < len(k) else "") + "\n"); t += d
    return "\n".join(ra)


def xuat(ds, pts, thu_muc, tong, thong_tin):
    o = Path(thu_muc); o.mkdir(parents=True, exist_ok=True); w = lambda t, s: (o / t).write_text(s, "utf-8"); j = lambda x: json.dumps(x, ensure_ascii=False, indent=1) + "\n"
    for i, c in enumerate(ds): c["id"] = f"C{i + 1:03d}"
    w("kich-ban.json", j({"v": "kich-ban-1", **thong_tin, "giay": tong, "cau": ds})); w("loi-binh.txt", "".join(f"{c['vai']}|{c['cau']}\n" for c in ds)); w("ban-thao.txt", "".join((f"{c['van']}|" if len(pts) > 1 else "") + f"{c['luot']}|{c['loai']}|{c['vai']}|{c['cau']}\n" for c in ds)); w("phu-de.srt", srt(ds))
    w("timeline.json", j({"v": "timeline-1", "fps": 30, "khung": thong_tin["khung"], "giay": tong, "mon": [p["mon"] for p in pts], "moc": thong_tin.get("moc", "ước tính"), "canh": dao_dien(ds, pts)}))
    w("cotuong-script.txt", "".join(f"{c['luot']}|{c['cau']}\n" for c in ds)); w("covua-script.json", j({"lines": [{"id": f"L{i + 1:03d}", "anchor": "intro" if not c["luot"] else "outro" if c["luot"] == len(next(p for p in pts if p["id"] == c["van"])["nuoc"]) and c["loai"] == "K" else "ply", "ply": c["luot"], "beat": {"C": "tactical", "CK": "tactical", "K": "story", "X": "story"}[c["loai"]] if c["cuong_do"] < 3 or c["loai"] == "C" else "epic", "text": c["cau"]} for i, c in enumerate(ds)]}))
    if any(c.get("hoi") for c in ds): h = [c for c in ds if c.get("hoi")]; w("chuong.txt", "00:00 Mở màn\n" + "".join(f"{int(c['dau'] // 60):02d}:{int(c['dau'] % 60):02d} {c['hoi']}\n" for c in h if c["dau"] >= 10))
    md = [f"# Lời bình {', '.join(p['id'] for p in pts)}", "", f"Dài {tong:.0f} giây, {sum(so_tu(c['cau']) for c in ds)} từ. C là chuyên môn, K là kiếm hiệp, CK là nước đi kể bằng giọng kiếm hiệp, X là cảm xúc.", "", "| Giây | Lượt | Loại | Vai | Câu |", "|---|---|---|---|---|"]; w("loi-binh.md", "\n".join(md + [f"| {c['dau']:.1f} | {c['luot'] or 'mở'} | {c['loai']} | {c['vai']} | {c['cau']} |" for c in ds]) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("pt", nargs="+"); p.add_argument("-o", "--ra", required=True); p.add_argument("--kieu", choices=["shorts", "dai"], default="shorts"); p.add_argument("--giay", type=float, default=45); p.add_argument("--ti-le", default="mac-dinh", help="mac-dinh 60/30/10, kythu 25/70/5, phan-tich 75/20/5, hoặc tự ghi 50/40/10")
    p.add_argument("--ten", help="tên hai nhân vật, cách nhau bằng dấu phẩy; bỏ trống thì dùng tên kỳ thủ trong kỳ phổ"); p.add_argument("--hat", type=int, default=1); p.add_argument("--so", help="sổ câu đã dùng ở các tập trước (.jsonl), dùng để tránh lặp"); a = p.parse_args()
    if a.kieu == "shorts" and not 30 <= a.giay <= 60: sys.exit("Shorts phải từ 30 tới 60 giây")
    if a.kieu == "dai" and not 480 <= a.giay <= 3600: sys.exit("video dài phải từ 480 tới 3600 giây")
    tl = TI_LE.get(a.ti_le) or tuple(map(int, a.ti_le.split("/"))); pts = [json.loads(Path(x).read_text("utf-8")) for x in a.pt]; ten = [x.strip() for x in a.ten.split(",")] if a.ten else None
    if sum(tl) != 100 or len(tl) != 3: sys.exit("tỉ lệ phải gồm ba số cộng lại bằng 100")
    da = [m for x in Path(a.so).read_text("utf-8").splitlines() for m in json.loads(x)["mau"]] if a.so and Path(a.so).exists() else []
    v = CAU_HINH["tu_moi_giay"]; he_so, ds, tong = 1.0, None, 0
    for _ in range(9):                                      # chỉnh số từ tới khi thời lượng sát yêu cầu
        ds = viet(pts, a.giay * v["ke"] * he_so * .9, tl, a.kieu, ten, a.hat, da); moi = dat_gio(ds, v)
        if abs(moi - a.giay) <= max(1.5, .03 * a.giay): tong = moi; break
        if moi == tong and moi < a.giay: break
        he_so *= min(1.6, max(.6, a.giay / moi)); tong = moi
    if a.kieu == "shorts" and tong > 60: sys.exit(f"ra {tong:.0f} giây, quá 60 giây; giảm --giay")
    if tong < .9 * a.giay: print(f"LƯU Ý: ván này chỉ đủ chuyện cho {tong / 60:.1f} phút, không độn thêm. Muốn dài hơn thì gộp thêm ván.", file=sys.stderr)
    xuat(ds, pts, a.ra, tong, {"kieu": a.kieu, "ti_le_dat": list(tl), "khung": "1080x1920" if a.kieu == "shorts" else "1920x1080", "hat": a.hat, "van": [p["id"] for p in pts], "nhan_vat": ten or pts[0].get("ben")})
    tk = Counter()
    for c in ds: tk[GOC_LOAI[c["loai"]]] += so_tu(c["cau"])
    print(f"{len(ds)} câu, {sum(tk.values())} từ, {tong:.1f} giây; chuyên môn {100 * tk['C'] / sum(tk.values()):.0f}, kiếm hiệp {100 * tk['K'] / sum(tk.values()):.0f}, cảm xúc {100 * tk['X'] / sum(tk.values()):.0f} phần trăm")


if __name__ == "__main__": main()
