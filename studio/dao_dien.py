"""Đạo diễn thời gian (Timeline Director): ghép lời, giọng, nước đi, dấu chiến thuật, hiệu ứng, máy quay, tiếng động thành một timeline.

Nguyên tắc: giọng đọc là gốc thời gian. Quân xuất phát đúng mốc ^ trong câu. Nước chưa kịp xong thì câu sau chờ, không ép giọng, không bỏ nước."""
import hashlib
import json
import math

from . import LoiStudio, cau_hinh, don_danh, don_the, tieng_tran
from .chuyen_dong import CD, giay
from .loi_binh import cuong_do
from .may_quay import MQ
from .van import di_bien

NGHI = {"phan": .28, "ke": .32, "cao": .42}
UU = ["phan-sat", "song-phao", "ma-ngoa-tao", "song-xe", "xe-phao", "chieu-doi", "chieu-mo", "xien", "don-doi", "ghim", "thi-xe", "thi-phao", "thi-ma", "thi-quan", "bay-khai-cuoc", "phao-dau", "nhap-thanh", "phong-cap", "qua-duong"]
AT = cau_hinh("am-thanh")
MANH = {"thi-quan", "xuat-sac", "chieu-het", "don-doi", "chieu-doi", "xien", "phan-sat", "sat-cuc"}
MAU_BEN = {"co-vua": [(255, 236, 180), (170, 190, 255)], "co-tuong": [(255, 170, 90), (130, 214, 255)], "co-up": [(255, 170, 90), (130, 214, 255)]}
LAT = {k: tuple(v) for k, v in cau_hinh("giao-dien")["lat"].items()}


def dau_ky_pho(vans):
    """Dấu của mọi thứ trong kỳ phổ mà hình có vẽ ra: tên người, giải, kết quả, thế đầu, từng nước. Nằm trong timeline nên sửa kỳ phổ là mảnh hình cũ và phiếu duyệt cũ hết hiệu lực."""
    return hashlib.sha256(json.dumps([[v.id, v.mon, v.ben, v.giai, v.may, v.kq, v.loai, v.fen[0], [n.m for n in v.nuoc]] for v in vans], ensure_ascii=False).encode()).hexdigest()[:16]


class DaoDien:
    def __init__(s, vans, pts, ds, tieng, cau_hinh_video):
        s.vans, s.pts, s.ds, s.tieng, s.ch = vans, pts, ds, tieng, cau_hinh_video; s.tl = {"v": "timeline-1", "kho": s.ch["kho"], "w": s.ch["w"], "h": s.ch["h"], "fps": s.ch["fps"], "tieu_de": s.ch["tieu_de"], "phong_cach": s.ch.get("phong_cach", "kiem-hiep"), "mo": .25, "dong": .55, "van": [v.id for v in vans], "pha": [], "cau": [], "dau": [], "hieu_ung": [], "may_quay": [], "tieng": [], "hud": [], "the": []}
        s.don = [{i: don_the.nhan_don(v, i, p if p.get("may") else None) for i in range(1, len(v.nuoc) + 1)} for v, p in zip(vans, pts)]; s.t_mq = -9.0; s.hat = 0

    # --- một nước đi ---
    def _nhip(s, van, n, dons, vai, tua, lai=False):
        if lai: return "xem-lai"
        if tua: return "tua"
        if "nhap-thanh" in n.dac_biet: return "nhap-thanh"
        if any(d["don"] in MANH for d in dons) or vai == "cao" and (n.bat or n.chieu): return "manh"
        return "an-quan" if n.bat else "thuong"

    def dai_nuoc(s, van, n, nhip):
        d = giay(nhip); a = 0
        if nhip == "thuong": d = min(.45, max(.25, .24 + .035 * math.dist(n.tu, n.den)))          # đi xa thì lâu hơn một chút
        if n.lat: a = .06 + giay("lat")
        if n.phong: a = .04 + giay("phong-cap")
        return d, a

    def nuoc(s, iv, n, t, nhip, pha, gia=False, han=None):
        """Đặt một nước vào pha, kèm tiếng, hiệu ứng và dấu đòn đã xác minh. Trả thời điểm nước đó xong hẳn."""
        van = s.vans[iv]; d, a = s.dai_nuoc(van, n, nhip); lat = giay("lat" if n.lat else "phong-cap") if a else 0
        if han and d + a > han:          # câu nói nhanh hơn quân chạy: rút trong khoảng cho phép, nước mạnh hạ về nhịp thường trước
            d = max(.25 if not n.bat else .30, min(d, han - a)); lat = max(CD["lat" if n.lat else "phong-cap"]["khoang"][0] / 1000, min(lat, han - d - .06)) if a else 0; a = lat + .06 if a else 0; nhip = nhip if d >= .45 or nhip != "manh" else "an-quan" if n.bat else "thuong"
        t1 = t + d; x = {"luot": n.stt, "t0": round(t, 4), "t1": round(t1, 4), "nhip": nhip}
        if a: x["tl0"], x["tl1"] = round(t1 + a - lat, 4), round(t1 + a, 4)
        pha["nuoc"].append(x); s.hat += 1; cham = t + d * .93 if n.bat else t1; yeu = -7 if nhip == "tua" else 0; mau = MAU_BEN[van.mon][n.ben]; dons = [] if gia else s.don[iv].get(n.stt, []); ten = {k["don"]: k for k in dons}
        s._tieng_quan(van, n, t, cham, nhip, yeu, gia); xong = x.get("tl1", t1)
        if n.xe: s._tieng("dat-quan", t1 + .05, -3)
        if n.bat and nhip != "tua": h = math.degrees(math.atan2(n.tu[1] - n.den[1], n.den[0] - n.tu[0])); s._hu(f"don-{n.quan.ma}", t, cham - t + don_danh.SAU, o=n.o_bat, tu=n.tu, den=n.o_bat if n.o_bat != n.den else n.den, cham=round(cham, 4), mau=mau)
        if nhip == "manh": s._hu("kiem-khi", t, d + .28, tu=n.tu, den=n.den, mau=mau); s._tieng("kiem", t + .02, -4)
        if n.lat: lo = (x["tl0"] + x["tl1"]) / 2; s._lat(n, lo, nhip == "tua")
        if n.phong: s._hu("cot-sang", x["tl0"], .9, o=n.den, mau=(255, 226, 140)); s._tieng("hoa-quan", x["tl0"], -2)
        if gia: return xong
        dai = min(2.4, 1.5 if nhip != "tua" else .3)
        if n.het:
            k = van.o_tuong(n.stt, 1 - n.ben); s._hu("song-xung-kich", t1, .9, o=k, mau=(255, 90, 70)); s._dau("duong", "chieu", t1 + .05, 1.6, o=[ten["chieu-het"]["o"][1], k]); s._dau("vong", "chieu", t1, 9, o=[k]); s._hu("ket-tran", t1 + .35, 99, o=k, mau=(255, 206, 110)); s._tieng("chieu-het", t1, 0); return max(xong, t1 + giay("het"))
        if n.chieu and nhip != "tua":
            c = ten.get("chieu", {}).get("o", []); k = c[0] if c else None
            for o in c[1:]: s._dau("duong", "chieu", xong + .02, dai, o=[o, k])
            if k: s._dau("vong", "chieu", xong, dai, o=[k])
            s._tieng("chieu", xong + .03, -3)
        elif n.chieu: s._tieng("chieu", xong, -9)
        if nhip == "tua": return xong
        if "xuat-sac" in ten: s._hu("tia-sang", xong, .95, o=n.den, mau=(255, 220, 130)); s._dau("huy-hieu", "xuat-sac", xong + .05, 2.6, o=n.den)
        elif "sai-lam" in ten: s._dau("huy-hieu", "sai-lam", xong + .05, 2.6, o=n.den)
        if "don-doi" in ten:
            for o in ten["don-doi"]["o"][:3]: s._dau("mui-ten", "tan-cong", xong + .08, 2.2, tu=n.den, den=o)
        for k in ("ghim", "xien"):
            if k in ten: q = ten[k]; s._dau("ghim" if k == "ghim" else "duong", "ghim" if k == "ghim" else "de-doa", xong + .08, 2.2, o=[q["tu"], *q["o"]])
        dung = next((d for d in UU if d in ten and d != "sai-lam"), None)
        if dung: s.tl["hud"].append({"t0": round(xong, 3), "t1": round(xong + 2.6, 3), "tieu_de": ten[dung]["ten"], "nguon": "don"})
        return xong

    def _lat(s, n, t, tua):
        """Mỗi quân lật ra một kiểu sáng và một cao độ riêng: Xe rực vàng, Pháo đỏ lửa, Mã lam, Tốt nhạt, Sĩ lục, Tượng tím."""
        m = LAT[n.lat]; s._tieng("lat-quan", t - .16, -8 if tua else -2); s._tieng(f"lo-{n.lat}", t, -10 if tua else -5); tua or s._tieng(f"hien-{n.lat}", t, AT["hien_db"], s.hat % tieng_tran.BAN)
        if tua: return s._hu("loe-chieu", t - .02, .4, o=n.den, mau=m)
        if n.lat in "RCN": s._hu("tia-sang", t - .05, 1.15 if n.lat == "R" else .9, o=n.den, mau=m); s._hu("song-xung-kich", t, .8 if n.lat == "R" else .6, o=n.den, mau=m)
        elif n.lat in "AB": s._hu("cot-sang", t - .10, .8, o=n.den, mau=m)
        else: s._hu("loe-chieu", t - .04, .6, o=n.den, mau=m); s._hu("bui-muc", t, .5, o=n.den, mau=m)

    def _tieng_quan(s, van, n, t, cham, nhip, yeu, gia):
        """Tiếng của đúng quân đang đi. Tua nhanh và biến thử thì chỉ tiếng gỗ. Quân còn úp thì tiếng chung, không để tai đoán ra quân."""
        if nhip == "tua" or gia: return s._tieng("an-quan" if n.bat else "dat-quan", cham, yeu - (3 if gia else 0))
        if n.bat: ten = tieng_tran.ten_an(van.mon, n.quan.ma); s._tieng(ten, cham, AT["tran_db"] + tieng_tran.BU.get(ten, 0), s.hat % tieng_tran.BAN); return s._tieng("dat-quan", cham, -6)
        s._tieng("dat-quan", cham, yeu); n.quan.ma != "X" and s._tieng(f"di-{n.quan.ma}", t, AT["buoc_db"], s.hat % tieng_tran.BAN)

    def _tieng(s, ten, t, db=0, hat=0): s.tl["tieng"].append({"ten": ten, "t": round(max(t, 0), 4), "db": db, **({"hat": hat} if hat else {})})
    def _hu(s, ten, t, dai, **k): s.tl["hieu_ung"].append({"ten": ten, "t0": round(t, 4), "t1": round(t + dai, 4), "hat": s.hat, **k})
    def _dau(s, loai, kieu, t, dai, **k): s.tl["dau"].append({"loai": loai, "kieu": kieu, "t0": round(t, 4), "t1": round(t + dai, 4), **k})

    # --- cả tập ---
    def lap(s):
        tl, t = s.tl, s.ch.get("cho_dau", .35); iv = s.ds[0]["van"]; bd = s._bat_dau(iv); pha = s._pha(iv, 0.0, bd); i = bd; ban = 0.0; s._tieng("gio", 0, -8); s._tieng("trong", .02, -4)
        for c, g in zip(s.ds, s.tieng):
            van = s.vans[c["van"]]
            if c["van"] != iv: iv = c["van"]; t += .5; bd = s._bat_dau(iv); pha = s._pha(iv, t - .3, bd); i, ban = bd, t; s._tieng("chuyen-canh", t - .3, -4); s._mq(t - .3, None)
            t = max(t, ban - s._cho_som(c, g, i)); t0, t1 = t, t + g["dai"]; moc = [t0 + m for m, _ in g["moc"]]; den = max(c["luot"], i); can = list(range(i + 1, den + 1))
            if pha["loai"] != "chinh": pha = s._pha(iv, max(t0 - .28, ban), i)
            if len(can) > 12 and van.mon == s.vans[iv].mon:          # nhảy xa: hòa cảnh tới sát chỗ cần kể, không chạy hàng chục nước
                i = den - 1; pha = s._pha(iv, max(t0 - .1, ban), i); can = list(range(i + 1, den + 1)); s._tieng("chuyen-canh", t0 - .1, -7)
            bien = [l for l in c["lenh"] if l["lenh"] in ("bien", "lai")]; m_nuoc = moc[:len(moc) - len(bien)] if bien and len(moc) > len(can) else moc
            xong = s._nhom(iv, can, m_nuoc or [t0 + .12], t1, c["vai"], pha, ban) if can else ban; i = den; ban = max(ban, xong)
            for l in bien: td = moc[-1] if len(moc) > len(can) else max(t0 + .15, ban + .1); pha, ban = s._nhanh(iv, l, max(td, ban + .05), t1, i)
            s._lenh(c, van, t0, max(t1, xong), xong if can else t0 + .1, i); manh = c["vai"] == "cao"
            tl["cau"].append({"id": c["id"], "van": van.id, "luot": c["luot"], "loai": c["loai"], "vai": c["vai"], "cau": c["cau"], "dau": round(t0, 4), "cuoi": round(t1, 4), "tieng": g.get("tieng"), "cuong_do": cuong_do(c), "tep": g["tep"], "moc": [{"t": round(t0 + m, 4), "kieu": k} for m, k in g["moc"]]})
            if manh and can: s._mq_tu(van, van.nuoc[den - 1], moc[0] if moc else t0, max(t1, xong))
            t = t1 + NGHI[c["vai"]]
            for l in c["lenh"]:
                if l["lenh"] == "cho": tl.setdefault("nghi_co_y", []).append([round(t1, 3), round(t + l["giay"], 3)]); [s._tieng("dat-quan", t1 + .5 + k, -12) for k in range(int(l["giay"]))]; t += l["giay"]
        cuoi = max(tl["cau"][-1]["cuoi"] + .9, ban + .5); s._ket(cuoi); tl["dau_ky_pho"] = dau_ky_pho(s.vans); return tl

    def _cho_som(s, c, g, i):
        """Câu mới được cất lên trước khi nước cũ xong bao lâu: tối đa tới mốc đi quân đầu tiên của nó."""
        return (g["moc"][0][0] if g["moc"] else .12 if c["luot"] > i else .6) - .02

    def _bat_dau(s, iv):
        """Video mở ở thế ngay trước nước đầu tiên được nhắc. Câu mở có thể nói về chính thế đó."""
        ls = [c["luot"] for c in s.ds if c["van"] == iv]; dau = ls[0]; n = [x for x in ls if x > dau]
        if s.ch.get("ca_van") or dau == 0 and (not n or n[0] <= 6): return 0
        return max(0, dau - 1) if any("^" in c["loi"] for c in s.ds if c["van"] == iv and c["luot"] == dau) else dau if dau else n[0] - 1

    def _pha(s, iv, t, tu_the, loai="chinh", **k): p = {"t0": round(t, 4), "loai": loai, "van": iv, "tu_the": tu_the, "nuoc": [], **k}; s.tl["pha"].append(p); return p

    def _nhom(s, iv, can, moc, t1, vai, pha, ban):
        """Xếp nhiều nước vào các mốc ^ của câu. Đủ mốc thì mỗi nước một mốc; thiếu mốc thì các nước đầu chạy nhanh ở mốc đầu."""
        van = s.vans[iv]; k = min(len(moc), len(can)); nhom = [can[:len(can) - k + 1]] + [[x] for x in can[len(can) - k + 1:]]; t = ban
        for j, (ns, m) in enumerate(zip(nhom, moc)):
            t = max(t + .02, m); het = moc[j + 1] if j + 1 < k else max(t1 + .15, t + .6); cho = [s._can(iv, x, vai, False) for x in ns]; tua = len(ns) > 1 and sum(cho) + CD["nghi_giua_hai_nuoc"] / 1000 * len(ns) > het - t
            for x in ns: n = van.nuoc[x - 1]; nh = s._nhip(van, n, s.don[iv].get(x, []), vai, tua and x != ns[-1]); t = s.nuoc(iv, n, t, nh, pha, han=max(.3, moc[j + 1] - t - .10) if j + 1 < k and len(ns) == 1 else None) + CD["nghi_giua_hai_nuoc"] / 1000
        return t

    def _can(s, iv, x, vai, tua): van = s.vans[iv]; n = van.nuoc[x - 1]; return sum(s.dai_nuoc(van, n, s._nhip(van, n, s.don[iv].get(x, []), vai, tua)))

    def _nhanh(s, iv, l, t, t1, i):
        """Biến giả định hoặc xem lại: chạy trên một pha riêng rồi trả về ván thật."""
        van = s.vans[iv]; s._tieng("chuyen-canh", t, -8)
        if l["lenh"] == "bien": goc = i if l.get("tu") is None else l["tu"]; ds = [n for n, _ in di_bien(van, goc, l["nuoc"])]; p = s._pha(iv, t, goc, "bien", bien=l["nuoc"]); lai = False
        else: ds = [van.nuoc[l["luot"] - 1]]; p = s._pha(iv, t, l["luot"] - 1, "xem-lai"); lai = True; s._mq(t, [ds[0].den, ds[0].tu, van.o_tuong(l["luot"], 1 - ds[0].ben)], "xem-lai")
        if not ds: raise LoiStudio("timeline", "biến phân tích rỗng")
        cho = max(.34, (t1 - t - .35) / len(ds)); u = t + .34
        for n in ds:
            nh = "xem-lai" if lai else "thuong"; x = s.nuoc(iv, n, u, nh, p, gia=True); not lai and s._dau("mui-ten", "bien", u, max(cho, .7), tu=n.tu, den=n.den); u = max(u + cho, x + .05)
        ve = max(u, t1); s._pha(iv, ve, i); s._tieng("chuyen-canh", ve, -10); return s.tl["pha"][-1], ve + giay("chuyen-the")

    def _lenh(s, c, van, t0, t1, sau, i):
        for l in c["lenh"]:
            if l["lenh"] == "dau": s._dau(l["loai"], l["kieu"], sau + .05, max(1.1, t1 + .25 - sau), **{k: l[k] for k in ("o", "tu", "den") if k in l})
            elif l["lenh"] == "ten": s.tl["hud"].append({"t0": round(t0, 3), "t1": round(t1 + 1.6, 3), "tieu_de": l["ten"], "nguon": "kich-ban"})
            elif l["lenh"] == "gan": s._mq(t0, l["o"], "cao-trao"); s._mq(max(t1, t0 + 2.2), None)
            elif l["lenh"] == "toan": s._mq(t0, None)

    def _mq(s, t, o, mau="toan-canh"): s.tl["may_quay"].append({"t": round(max(t, 0), 3), "ti_le": 1.0} if not o else {"t": round(max(t, 0), 3), "o": [tuple(x) for x in o], **MQ["mau"][mau]}); s.t_mq = t

    def _mq_tu(s, van, n, t, t1):
        """Tự phóng nhẹ vào điểm nóng ở câu cao trào, cách nhau tối thiểu 'cach' giây, rồi trả về toàn cảnh."""
        if t - s.t_mq < MQ["cach"] or n.xe: return
        dons = s.don[s.vans.index(van)].get(n.stt, []); k = van.o_tuong(n.stt, 1 - n.ben); s._mq(t - .15, [n.den, n.tu] + ([k] if n.chieu or n.het else []), "cao-trao" if n.het or any(d["don"] in MANH for d in dons) else "diem-nong")
        if not n.het: s._mq(min(max(t1, t + 1.8), t + MQ["giu_toi_da"]), None)

    def _ket(s, cuoi):
        """Chốt độ dài, cắt mọi sự kiện còn mở, tự tắt dấu cũ khi nước mới xuất phát."""
        tl = s.tl; fps = tl["fps"]; tl["khung"] = math.ceil(cuoi * fps); tl["tong"] = round(tl["khung"] / fps, 4); s._tieng("ket", max(0, tl["tong"] - 1.9), -5); di = sorted((x["t0"], p["loai"]) for p in tl["pha"] for x in p["nuoc"]) + [(p["t0"], "") for p in tl["pha"][1:]]; di = sorted(d[0] for d in di)
        for x in tl["dau"]:          # dấu thuộc về thế cờ lúc nó hiện, thế đổi thì dấu tắt
            sau = next((t for t in di if t > x["t0"] + .02), None)
            if sau is not None: x["t1"] = round(min(x["t1"], sau + .12), 4)
        for k in ("dau", "hieu_ung", "hud"):
            for x in tl[k]: x["t1"] = min(x["t1"], tl["tong"])
            tl[k] = [x for x in tl[k] if x["t1"] - x["t0"] > .12]
        for a, b in zip(tl["pha"], tl["pha"][1:]):
            if a["nuoc"] and b["t0"] < max(x.get("tl1", x["t1"]) for x in a["nuoc"]) - .001: raise LoiStudio("timeline", f"pha sau chen vào nước {a['nuoc'][-1]['luot']} chưa xong")
        for p in tl["pha"]:
            for a, b in zip(p["nuoc"], p["nuoc"][1:]):
                if b["t0"] < a.get("tl1", a["t1"]): raise LoiStudio("timeline", f"nước {b['luot']} xuất phát khi nước {a['luot']} chưa xong")
        tl["tieng"].sort(key=lambda x: x["t"]); tl["may_quay"].sort(key=lambda x: x["t"])


def kiem_dong_bo(tl):
    """Độ lệch giữa mốc giọng và lúc quân xuất phát, sau khi làm tròn về khung hình, tính bằng mili giây."""
    nuoc = {(p["van"], x["luot"]): x for p in tl["pha"] if p["loai"] == "chinh" for x in p["nuoc"]}; ra = []; truoc = {}
    for c in tl["cau"]:
        iv = tl["van"].index(c["van"]); a = truoc.get(iv); moi = sorted(l for (v, l) in nuoc if v == iv and l <= c["luot"] and l > (a or 0)); truoc[iv] = c["luot"]; k = len(c["moc"])
        for m, l in zip(c["moc"][::-1], moi[::-1]): t = nuoc[iv, l]["t0"]; khung = math.ceil(t * tl["fps"] - 1e-6) / tl["fps"]; ra.append({"cau": c["id"], "luot": l, "lech_ms": round(1000 * abs(khung - m["t"]), 1), "moc": m["kieu"]})
        if k > len(moi): pass
    return ra
