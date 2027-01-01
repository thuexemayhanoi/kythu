"""Hội đồng engine cờ tướng: nhiều engine cùng chấm từng thế, so ý kiến, chỗ nào bất đồng hoặc hệ trọng thì hỏi lại sâu hơn và hỏi chéo nước của nhau.

Chủ lực (engine đứng đầu hoi_dong, chọn theo giải đấu nội bộ) quyết con số và nước hay nhất. Các engine khác phản biện: đưa nước của mình cho chủ lực chấm, buộc hỏi sâu thêm khi trái ý. Không lấy trung bình cộng, vì trung bình với máy yếu hơn làm mờ sai lầm thật.

Không giới hạn số lần hỏi: kết quả từng thế nằm trong cache SQLite, hỏi lại không tốn máy. Kỳ phổ chỉ được đọc, không bao giờ bị sửa.
Engine nào hỏng thì bỏ ra khỏi hội đồng và ghi lại; còn một engine vẫn làm tiếp. Dùng trong studio/phan_tich.py; chạy riêng: python3 -m dau_truong.hoi_dong <mã ván>"""
import hashlib
import json
import math
import sqlite3
import sys
import threading
import time

from . import may_tuong as mt
from .dong_co import GOC, LoiEngine

KHO_NHO = GOC / ".cache/phan-tich/the-co-tuong.sqlite"; PB = 3; PB_THE = 1          # PB: cách gộp ý kiến; PB_THE: câu trả lời của từng engine. Đổi cách gộp thì không phải hỏi lại engine
LECH, NHAY, NGHI = .12, .12, .08            # hai engine lệch từ 12 điểm phần trăm là bất đồng; một nước đổi từ 12 điểm là hệ trọng; tụt từ 8 điểm thì nghi là sai, phải đối chứng
HE_SO = {"duffish": .4}                     # Duffish chậm gấp hai rưỡi chủ lực trên mỗi nút; cho ít nút hơn để hai bên nghĩ ngang giờ, không ai phải chờ ai
CUNG_TAM = lambda m: mt.DS.get(m, {}).get("danh_gia", "NNUE").startswith("NNUE")          # engine không mạng yếu hơn hẳn và mù bù quân dài hạn: nó gợi nước, được hỏi sâu thêm một bậc, nhưng một mình nó trái ý thì không đủ để gọi là bất đồng


def cua(c, th):
    """Cửa thắng của bên đang đi, 0 tới 1. Engine tự khai thắng hòa thua thì tin, không thì đổi điểm theo mô hình hai tham số đã khớp (engine/co-tuong/thang.json)."""
    if c["diem"] is None: return None
    if abs(c["diem"]) >= 29000: return float(c["diem"] > 0)
    if c.get("wdl"): return (c["wdl"][0] + c["wdl"][1] / 2) / 1000
    return tu_diem(c["diem"], th.get("a", 0), th.get("b", 400))


def tu_diem(x, a, b):
    """Thắng khi điểm vượt ngưỡng a, hòa quanh 0, độ dốc b. Hòa tính nửa điểm."""
    f = lambda z: 1 / (1 + math.exp(max(-60, min(60, z)))); return (1 + f((a - x) / b) - f((a + x) / b)) / 2


class KhoNho:
    """Cache theo từng thế: khóa gồm engine, phiên bản, thế cờ kèm các nước đã đi, số nút, số phương án, nước được hỏi."""
    def __init__(s, tep=None):
        s.tep = tep or KHO_NHO; s.tep.parent.mkdir(parents=True, exist_ok=True); s.k = threading.Lock(); s.db = sqlite3.connect(s.tep, check_same_thread=False, timeout=60); s.db.execute("create table if not exists the (k text primary key, v text)"); s.trung = s.moi = 0
    def hoi(s, khoa, ham):
        k = hashlib.sha256(json.dumps(khoa, ensure_ascii=False).encode()).hexdigest()[:24]
        with s.k: r = s.db.execute("select v from the where k=?", (k,)).fetchone()
        if r: s.trung += 1; return json.loads(r[0])
        v = ham(); s.moi += 1
        with s.k: s.db.execute("insert or replace into the values (?,?)", (k, json.dumps(v, ensure_ascii=False))); s.db.commit()
        return v
    def dong(s): s.db.close()


class HoiDong:
    dem = False
    def __init__(s, cac=None, kho=None, tao=None):
        s.tao = tao or mt.MayTuong; s.hong = {}; co = mt.san_co() if tao is None else (cac or mt.HOI_DONG); s.ma = [m for m in (cac or mt.HOI_DONG) if m in co]; s.hong |= {m: "chưa cài" for m in (cac or mt.HOI_DONG) if m not in co}
        if not s.ma: raise LoiEngine("không có engine cờ tướng nào. Chạy: python3 engine/co-tuong/cai.py")
        s.kho = kho or KhoNho(); s.may = {}; s.kq = {}; s.thang = 400

    def _hoi(s, ma, vt, nut, dong=1, chi=None):
        """Hỏi một engine một thế. Engine chết thì mở lại một lần; chết nữa thì loại khỏi hội đồng."""
        nut = max(1, int(nut * HE_SO.get(ma, 1))); c = mt.DS.get(ma, {})
        def chay():
            for lan in (0, 1):
                try:
                    if ma not in s.may: s.may[ma] = s.tao(ma)
                    e = s.may[ma]; e.moi(); r = e.nghi(vt, nut=nut, dong=dong, chi=chi)
                    if r["diem"] is None or r["nuoc"] in (None, "(none)"): raise LoiEngine(f"{ma}: không trả điểm")
                    return r
                except (LoiEngine, ValueError, IndexError) as l:
                    x = s.may.pop(ma, None)
                    try: x and x.dong()
                    except Exception: pass
                    loi = l
            raise LoiEngine(str(loi))
        return s.kho.hoi([PB_THE, ma, c.get("commit"), c.get("mang"), vt, nut, dong, sorted(chi or [])], chay)

    def _vong(s, viec):
        """viec: [(chỉ số, vị trí, nút, số phương án, nước hỏi)]. Mỗi engine một luồng, trả {ma: {chỉ số: kết quả}}."""
        ra = {m: {} for m in s.ma}
        def lam(m):
            for i, vt, nut, dong, chi in viec:
                try: ra[m][i] = s._hoi(m, vt, nut, dong, chi)
                except LoiEngine as l: s.hong[m] = str(l); return
        ts = [threading.Thread(target=lam, args=(m,)) for m in s.ma]; [t.start() for t in ts]; [t.join() for t in ts]
        for m in list(s.ma):
            if m in s.hong: s.ma.remove(m)
        if not s.ma: raise LoiEngine(f"cả hội đồng engine đều hỏng: {s.hong}")
        return ra

    def doc_van(s, vts, bac_nut, di=None):
        """Chấm mọi thế của ván. vts: [(câu lệnh position, bên đang đi, đã hết cờ chưa)] theo thứ tự, mục thứ ba bỏ trống được. bac_nut: số nút ba bậc (thường, hệ trọng, bất đồng). di: các nước đã đi trong ván.
        Nước nào bị nghi là sai thì cho mọi engine so nó với nước tốt nhất ngay trong cùng một thế, xác nhận rồi mới tính là sai."""
        t0 = time.monotonic(); thuong, he_trong, bat_dong = bac_nut; xong = {i for i, x in enumerate(vts) if x[2:] and x[2]}; L = [i for i in range(len(vts)) if i not in xong]; v = s._vong([(i, vts[i][0], thuong, 1, None) for i in L]); gop = {i: s._gop({m: v[m][i] for m in s.ma}, 1) for i in L} | {i: {"nuoc": None, "wr": 0.0, "bien": [], "sau": 0, "nut": 0, "sat": -30000, "bac": 1, "lech": 0, "khac_nuoc": False, "dong_thuan": "luật", "y": {}, "khac": []} for i in xong}          # hết nước đi là thua, luật nói, không hỏi engine
        do = lambda i: gop[i]["wr"] if vts[i][1] == 0 else 1 - gop[i]["wr"]
        for bac, nut in ((1, he_trong), (2, bat_dong)):
            can = {i for i in L if gop[i]["bac"] == bac and len(s.ma) > 1 and (gop[i]["dong_thuan"] == "bất đồng" or bac == 1 and gop[i]["lech"] >= LECH and gop[i]["sat"] is None)} | ({k for i in L[1:] if abs(do(i) - do(i - 1)) >= NHAY for k in (i - 1, i)} if bac == 1 else set()); viec = []
            for i in sorted(can): chi = sorted({y["nuoc"] for y in gop[i]["y"].values()}); viec.append((i, vts[i][0], nut, len(chi), chi if len(chi) > 1 else None))          # nước của engine này đưa cho engine kia chấm
            if not viec: break
            v = s._vong(viec)
            for i, *_ in viec: gop[i] = s._gop({m: v[m][i] for m in s.ma if i in v[m]}, bac + 1)
        for i in reversed(range(len(di or []))):          # từ cuối ván ngược lên: thế sau chốt xong rồi mới xét nước dẫn tới nó
            g = gop[i]; truoc, sau = g["wr"], 1 - gop[i + 1]["wr"]
            if di[i] == g["nuoc"] or truoc - sau < NGHI or i + 1 == len(vts) - 1 and gop[i + 1]["sat"] is not None: continue
            for nut in (he_trong, bat_dong):
                v = s._vong([(i, vts[i][0], nut, 2, sorted([g["nuoc"], di[i]]))]); ck = {}
                for m in s.ma:
                    c = {x["nuoc"]: cua(x, mt.THANG.get(m, {})) for x in (v[m][i]["cac"] or [v[m][i]])}
                    if g["nuoc"] in c and di[i] in c: ck[m] = (c[g["nuoc"]], c[di[i]])
                if ck and len({x[0] - x[1] >= NGHI / 2 for m, x in ck.items() if CUNG_TAM(m)}) < 2 and abs(max(next(iter(ck.values()))) - g["wr"]) < NGHI: break          # các engine cùng ý và khớp với lần chấm trước thì thôi, không thì hỏi sâu thêm một bậc
            if not ck: continue
            a, b = next(iter(ck.values())); g["doi_chung"] = {"di": di[i], "cua_tot": round(a, 3), "cua_di": round(b, 3), "tung_may": {m: round(x[0] - x[1], 3) for m, x in ck.items()}}
            if g["sat"] is None: g["wr"] = max(a, b)
            if gop[i + 1]["sat"] is None: gop[i + 1]["wr"] = 1 - b
            if b > a and g["sat"] is None: g["nuoc"] = di[i]; g["bien"] = []          # nhìn sâu hơn thì nước đã đi lại tốt hơn: rút lời chê
        for i, (vt, *_) in enumerate(vts): s.kq[vt] = gop[i]
        dem = lambda f: sum(bool(f(g)) for g in gop.values()); s.tk = {"the": len(vts), "nut_ba_bac": list(bac_nut), "he_trong": dem(lambda g: g["bac"] > 1), "toi_bac_ba": dem(lambda g: g["bac"] > 2), "con_bat_dong": dem(lambda g: g["dong_thuan"] == "bất đồng"), "nuoc_bi_nghi": dem(lambda g: "doi_chung" in g), "giay": round(time.monotonic() - t0, 1), "lay_tu_cache": s.kho.trung, "tinh_moi": s.kho.moi, "may_hong": dict(s.hong)}; return gop

    def _gop(s, y, bac):
        """Gộp ý kiến: chủ lực (engine còn sống đứng đầu) quyết nước và cửa thắng, kể cả khi nước ấy do engine khác gợi ra. Ai thấy sát thì tin người ấy, vì đường sát đi lại được."""
        wr = {m: cua(r, mt.THANG.get(m, {})) for m, r in y.items()}; nuoc = {}
        for m, r in y.items():
            for c in (r["cac"] or [r]): nuoc.setdefault(c["nuoc"], {})[m] = cua(c, mt.THANG.get(m, {}))
            nuoc.setdefault(r["nuoc"], {}).setdefault(m, wr[m])          # nước engine chọn luôn có mặt, kể cả khi dòng biến cuối cùng bị cắt giữa chừng
        dau = next(iter(y)); sat = next((m for m, r in y.items() if abs(r["diem"]) >= 29000), None)
        if sat: chon = y[sat]["nuoc"]; w = wr[sat]
        else:
            chon = y[dau]["nuoc"]; w = wr[dau]
        ai = next((m for m in y if y[m]["nuoc"] == chon), dau); c = next((c for c in y[ai]["cac"] if c["nuoc"] == chon), y[ai]); lech = max(wr.values()) - min(wr.values()); tam = [w_ for m, w_ in wr.items() if CUNG_TAM(m)]; tam = tam if len(tam) > 1 else list(wr.values()); khac = len({r["nuoc"] for r in y.values()}) > 1
        return {"nuoc": chon, "wr": w, "bien": c["bien"], "sau": max((r["sau"] or 0) for r in y.values()), "nut": sum(r["nut"] or 0 for r in y.values()), "sat": y[sat]["diem"] if sat else None, "bac": bac, "lech": round(lech, 3), "khac_nuoc": khac, "dong_thuan": "một engine" if len(y) == 1 else "bất đồng" if max(tam) - min(tam) >= LECH and not sat else "gần nhau" if khac else "nhất trí",
                "y": {m: {"nuoc": r["nuoc"], "wr": round(wr[m], 3), "sau": r["sau"], "nut": r["nut"], "bien": r["bien"][:8]} for m, r in y.items()}, "khac": [{"nuoc": n, "wr": round(sum(d.values()) / len(d), 3)} for n, d in nuoc.items() if n != chon]}

    def nghi(s, vt, nut=None, ms=None):
        """Cùng dạng trả lời với DongCo.nghi, để phan_tich.py của skill dùng y như một engine."""
        g = s.kq.get(vt) or s.doc_van([(vt, 0)], (nut, nut, nut))[0]; w = round(1000 * g["wr"]); return {"nuoc": g["nuoc"], "diem": g["sat"] if g["sat"] is not None else round(400 * math.log(min(max(g["wr"], 1e-4), 1 - 1e-4) / (1 - min(max(g["wr"], 1e-4), 1 - 1e-4)))), "sau": g["sau"], "nut": g["nut"], "bien": g["bien"], "wdl": [w, 0, 1000 - w]}

    def dong(s):
        for e in s.may.values():
            try: e.dong()
            except Exception: pass
        s.may = {}; s.kho.dong()
    def __enter__(s): return s
    def __exit__(s, *_): s.dong()


def hieu_chuan(tep_ra=None, nut=60_000, moi_van=5, chu="fairy"):
    """Khớp thang đổi điểm của từng engine không có WDL: cùng một loạt thế lấy từ ván thật, tìm thang làm cửa thắng của nó gần với WDL của chủ lực nhất."""
    from .tro_choi import tao
    vts = []
    for t in sorted((GOC / "ky-pho/co-tuong").glob("*.json")):
        d = json.loads(t.read_text("utf-8"))
        if not isinstance(d, dict) or "moves" not in d: continue
        v = tao("co-tuong"); ns = [mt.doi_hang(x, 1) for x in d["moves"]]; lay = {round(len(ns) * (k + 1) / (moi_van + 1)) for k in range(moi_van)}
        for i, x in enumerate(ns):
            if i in lay and not v.ket_qua: vts.append(v.vi_tri(0))
            if v.ket_qua and not v.duoc_xin_hoa: break
            v.di(x)
    with HoiDong([m for m in mt.san_co() if not mt.DS[m].get("chi_ms")]) as h: r = h._vong([(i, vt, nut, 1, None) for i, vt in enumerate(vts)])
    p = {i: cua(x, {}) for i, x in r[chu].items()}; ra = {}
    for m, ds in r.items():
        if m == chu or any(x.get("wdl") for x in ds.values()): continue
        cap = [(x["diem"], p[i]) for i, x in ds.items() if i in p and abs(x["diem"]) < 3000]; mat = lambda a, b: sum((tu_diem(x, a, b) - q) ** 2 for x, q in cap) / len(cap); a, b, buoc = 60.0, 60.0, 40.0
        while buoc > .5:
            moi = min(((u, v) for u in (a - buoc, a, a + buoc) for v in (b - buoc, b, b + buoc) if u >= 0 and v >= 3), key=lambda t: mat(*t))
            if moi == (a, b): buoc /= 2
            else: a, b = moi
        ra[m] = {"a": round(a, 1), "b": round(b, 1), "mau": len(cap), "sai_trung_binh": round(math.sqrt(mat(a, b)), 3), "khop_voi": chu}
    (tep_ra or GOC / "engine/co-tuong/thang.json").write_text(json.dumps(ra, indent=1) + "\n", "utf-8"); return ra


if __name__ == "__main__":
    if sys.argv[1:] == ["hieu-chuan"]: print(json.dumps(hieu_chuan(), indent=1)); sys.exit()
    from studio.van import Van, tim
    from studio.phan_tich import phan_tich
    d = phan_tich(Van(*tim(sys.argv[1])), sys.argv[2] if sys.argv[2:] else "standard", "--lai" in sys.argv); print(json.dumps({"may": d["may"], "moc": d.get("moc")}, ensure_ascii=False, indent=1))
