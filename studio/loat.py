"""Sản xuất hàng loạt (Batch Production): cổng QA, chia mảnh, chạy lại có giới hạn, không làm trùng, đo hiệu suất.

Tệp yêu cầu: {"ten": "...", "chung": {tùy chọn chung}, "video": [{"van": "TH02", "kho": "ngang", ...}, ...]}
hoặc {"tu_dong": {"mon": "co-tuong", "so": 5, "bo_qua": [...]}} để máy tự chọn kỳ phổ.
Lấy từ bảng kênh: {"video": [{"clip": "KV002"}]}, hoặc {"kenh": {"tiep": 6, "mon": ""}} để làm các clip kế tiếp."""
import json
import re
import resource
import time
from pathlib import Path

from . import CACHE, GOC, LoiStudio, cau_hinh, doc, ghi, kenh, phan_tich, san_xuat
from .van import Van, tim

CONG = CACHE / "cong.json"


def _kho(mon):
    if mon == "co-up": return [(f, None) for f in sorted((GOC / "ky-pho/co-up/mau").glob("*.json"))]
    return [(f, None) for f in sorted((GOC / "ky-pho" / mon).glob("**/*")) if f.suffix in (".json", ".pgn")]


def cong(can=100):
    """Cổng QA trước khi chạy loạt: đi lại ít nhất 'can' ván mỗi môn, bàn dựng hình phải trùng trọng tài sau từng nước, quân úp không lộ ở dữ liệu công khai.
    Cờ úp: sinh ván ngẫu nhiên bằng chính trọng tài cho đủ số, vì kho lớn nằm ở nhánh khác hoặc chưa sinh xong."""
    import multiprocessing as mp
    import os
    kq = {}
    with mp.get_context("spawn").Pool(min(4, os.cpu_count() or 1)) as pool:
        for mon in ("co-vua", "co-tuong"):
            ds = _kho(mon); viec = (ds * (can // max(1, len(ds)) + 1))[:max(can, len(ds))]; r = pool.map(_mot_van, viec, 4); loi = [x for x in r if isinstance(x, str)]; kq[mon] = {"van": len(viec), "van_khac_nhau": len(ds), "nuoc": sum(x for x in r if not isinstance(x, str)), "loi": loi[:5], "so_loi": len(loi)}
        r = pool.map(_mot_van_up, range(can), 4)
    loi = [x for x in r if isinstance(x, str)]; nuoc, lat = (sum(x[k] for x in r if not isinstance(x, str)) for k in (0, 1))
    kq["co-up"] = {"van": can, "nuoc": nuoc, "lan_lat": lat, "loi": loi[:5], "so_loi": len(loi)}; r = {"dat": can >= 100 and not any(x["so_loi"] for x in kq.values()), "can": can, "mon": kq, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi(CONG, r); ghi(GOC / "bao-cao/cong-studio.json", {k: v for k, v in r.items() if k != "luc"}); return r


def _mot_van(viec):
    try: return len(Van(*viec).nuoc)
    except Exception as e: return f"{viec[0].name}: {e}"


def _mot_van_up(h):
    """Một ván cờ úp đi ngẫu nhiên đúng luật, đi lại qua Van, rồi soi xem có quân nào lộ trước khi đi không."""
    import random

    from dau_truong import co_up as U
    r = random.Random(h); g = U.CoUp(hat=h + 1); ms = []
    while not g.ket_qua and len(ms) < 90: m = r.choice(sorted(g.nuoc_hop_le())); g.di(m); ms.append(m)
    tam = CACHE / "cong-up"; tam.mkdir(parents=True, exist_ok=True); f = tam / f"ngau-nhien-{h}.json"; f.write_text(json.dumps({"v": "kythu-van-1", "mon": "co-up", "id": f"ngau-nhien-{h}", "hat": str(h + 1), "luat": "viet-nam", "do": "ngẫu nhiên", "den": "ngẫu nhiên", "kq": g.ket_qua[0] if g.ket_qua else "*", "nuoc": [{"m": m} for m in ms]}))
    try:
        v = Van(f); da = set()
        for i, t in enumerate(v.the):          # quân chưa đi thì chưa bao giờ có tên
            if i: da.add(v.nuoc[i - 1].quan.so)
            if any(q.ma not in "XK" and q.so not in da for q in t.values()): return f"{f.name}: thế {i} lộ quân chưa lật"
        if any(k in json.dumps(v.cong_khai()) for k in ('"hat"', '"xep"')): return f"{f.name}: moves.json lộ thế xếp gốc"
        return len(v.nuoc), sum(bool(n.lat) for n in v.nuoc)
    except Exception as e: return f"{f.name}: {e}"
    finally: f.unlink(missing_ok=True)


def yeu_cau(goc, ra, bam=None, github=None):
    """Đọc yêu cầu (tệp trong kho, hoặc các ô đã bấm trên GitHub), kiểm từng lựa chọn, khử trùng, chia việc cho từng máy."""
    b = json.loads(bam) if bam else None; yc = doc(goc)
    if b:          # bấm tay: dựng yêu cầu từ các ô
        c = {k: b[k] for k in ("mon", "kieu", "chat_luong", "phong_cach", "giong", "qa", "intro") if k in b} | {"fps": int(b["fps"])} | ({"muc": b["muc"]} if b["muc"] != "theo-kieu" else {}); van = b["van"].split(); clip = [v for v in van if kenh.la_ma(v)]; kho = ["ngang", "doc"] if b["kho"] == "ca-hai" else [b["kho"]]; so = max(1, min(30, int(b["so"] or 1)))
        if not van and b["kieu"].startswith("shorts"): clip = van = kenh.tiep(so, b["mon"])          # bỏ trống mã: lấy clip kế tiếp của môn đó trong bảng kênh
        if not van: van = tu_chon(b["mon"], so)
        if clip and len(clip) != len(van): raise LoiStudio("yêu cầu", "một lượt bấm chỉ dùng toàn mã clip hoặc toàn mã kỳ phổ")
        if clip: c = {k: v for k, v in c.items() if k not in ("mon", "kieu")}          # môn và kiểu đã ghi trong bảng kênh
        gop = not clip and san_xuat.KIEU[b["kieu"]].get("nhieu_van") and len(van) > 1; yc = {"ten": "bấm tay", "may": b["may"], "chung": c, "video": [{"clip" if clip else "van": v, "kho": k} for v in ([van] if gop else van) for k in kho]}
    ds = mo_rong(yc)
    if not ds: raise LoiStudio("yêu cầu", "không có video nào để làm")
    if len(ds) > 60: raise LoiStudio("yêu cầu", f"{len(ds)} video một lượt là quá nhiều, tối đa 60")
    ENG = {"co-vua": ".cache/engine/stockfish", "co-tuong": ".cache/engine/fairy\n.cache/engine/xiangqi-c07e94a5c7cb.nnue\n.cache/engine/co-tuong", "co-up": ".cache/engine/co-up"}; viec = []
    for i, y in enumerate(ds): v = [Van(*tim(m, y["mon"])) for m in y["van"]]; viec.append({"i": i, "ten": san_xuat.ma_video(y), "ma": re.sub(r"[^\w-]", "-", san_xuat.ma_video(y)), "mon": v[0].mon, "engine": ENG[v[0].mon]}); print(viec[-1]["ten"], y)
    ghi(ra, {"ten": yc.get("ten"), "video": ds}); may = max(1, min(14, int(yc.get("may") or 3)))
    if github:
        with open(github, "a", encoding="utf-8") as g: g.write(f"viec={json.dumps(viec)}\nn={len(ds)}\nmay={may}\nqa={'day-du' if any(y['qa'] == 'day-du' for y in ds) else 'nhanh'}\n")
    return viec


def _ung_vien_up(so, bo_qua, moi=3):
    """Lọc kho 10.000 ván cờ úp bằng điểm engine đã ghi sẵn: ván có thắng thua, 24 tới 140 lượt, thế trận đảo chiều mạnh nhất và lật ra nhiều quân mạnh. Trả vài ván cho mỗi video cần chọn."""
    from dau_truong.ky_pho import doc_kho
    ds = [(99.0, f, None) for f in sorted((GOC / "ky-pho/co-up/mau").glob("*.json"))]
    for f in sorted((GOC / "ky-pho/co-up").glob("bo-*/phan-*.jsonl.gz"))[:4]:
        for v in doc_kho(f):
            p = [n["p"] if i % 2 == 0 else 1 - n["p"] for i, n in enumerate(v["nuoc"]) if n.get("p") is not None]; ma = f"{f.parent.name}:{v['id']}"
            if v["kq"] not in ("1-0", "0-1") or not 24 <= len(v["nuoc"]) <= 140 or len(p) < 20 or ma in bo_qua: continue
            thua = min(p) if v["kq"] == "1-0" else 1 - max(p); ds.append((1 - thua + (v.get("ly") == "chiếu bí") * .3 - abs(len(p) - 60) / 200, f, str(v["id"])))          # bên thắng từng lâm nguy tới đâu
    return [(f, ma) for _, f, ma in sorted(ds, key=lambda x: (-x[0], str(x[1]), x[2] or ""))[:so * moi + 3]]


def tu_chon(mon, so, bo_qua=()):
    """Chọn kỳ phổ đáng làm: ván có thắng thua, có nhiều đòn thật, độ dài vừa phải. Chỉ dùng luật, chưa cần engine nên rất nhanh."""
    from .don_the import nhan_don
    gia = {"chieu-het": 6, "chieu-doi": 4, "phan-sat": 6, "xien": 2, "don-doi": 1, "ma-ngoa-tao": 3, "song-phao": 3, "phong-cap": 2, "chieu-mo": 2}; ds = []
    for f, ma in (_ung_vien_up(so, bo_qua) if mon == "co-up" else _kho(mon)):
        if f.stem in bo_qua: continue
        v = Van(f, ma)
        if v.tam_giu: continue          # ván chủ kênh bảo để lại
        if v.kq in ("1-0", "0-1") and 24 <= len(v.nuoc) <= 140: ds.append((sum(gia.get(d["don"], 0) for i in range(1, len(v.nuoc) + 1) for d in nhan_don(v, i)) / len(v.nuoc) ** .5, f"{f.parent.name}:{ma}" if ma else f.stem))
    return [m for _, m in sorted(ds, key=lambda x: (-x[0], x[1]))[:so]]


def mo_rong(yc):
    """Danh sách video cần làm, đã khử trùng theo mã."""
    c = yc.get("chung", {}); ds = [c | v for v in yc.get("video", [])]; t, k = yc.get("tu_dong"), yc.get("kenh")
    if k: ds += [c | {"clip": m} | {x: k[x] for x in ("kho",) if k.get(x)} for m in kenh.tiep(int(k.get("tiep", 3)), k.get("mon"))]
    if t: ds += [c | {"van": m, "mon": t["mon"]} for m in tu_chon(t["mon"], int(t.get("so", 1)), t.get("bo_qua", []))]
    ra, da = [], set()
    for v in ds:
        y = san_xuat.hoan_chinh(v); ma = san_xuat.ma_video(y)
        if ma not in da: da.add(ma); ra.append(y)
    return ra


def _da_xong(o, ma, y):
    """PASS thì thôi, trừ khi kịch bản, nước đi hay dòng trong bảng kênh đã sửa. Đang chờ duyệt thì làm lại nếu mã vẽ đổi, hoặc chạy lại khâu chấm nếu nay đã có phiếu khớp; hình và tiếng lấy từ cache."""
    from .kiem import DUYET
    f, p = o / "manifest.json", DUYET / f"{ma}.json"
    if not f.exists(): return False
    m = doc(f); t = o / "lam/timeline-day-du.json"
    if m.get("dau_vao") and m["dau_vao"] != san_xuat.dau_vao(y): return False
    if m["trang_thai"] != "CHỜ DUYỆT HÌNH": return m["trang_thai"] == "PASS"
    from .dung_hinh import dau_van_tay
    if not t.exists(): return True          # bản nhận về từ GitHub không kèm phần làm dở
    vt = dau_van_tay(doc(t)); return m.get("dau_vao") is not None and m["van_tay"] == vt and not (p.exists() and doc(p)["van_tay"] == vt)


def chay(yc, ra, manh=None, lai=2):
    """Chạy cả loạt. manh 'i/n': chỉ làm phần việc của máy thứ i. Video đã PASS hoặc chờ duyệt với đúng yêu cầu cũ thì bỏ qua. Trả số video hỏng."""
    ds = mo_rong(yc)
    if manh: i, n = map(int, manh.split("/")); ds = ds[i::n]
    if len(ds) > 1 and not (CONG.exists() and doc(CONG)["dat"]): print("chưa qua cổng QA, chạy cổng trước"); r = cong(100); r["dat"] or (_ for _ in ()).throw(LoiStudio("cổng QA", "chưa đạt, dừng sản xuất loạt"))
    ra = Path(ra); hong, so = 0, []
    for y in ds:
        ma = san_xuat.ma_video(y); o = ra / ma; f = o / "yeu-cau.json"
        if f.exists() and doc(f) == y and _da_xong(o, ma, y): print(f"bỏ qua {ma}: đã xong"); so.append({"ma": ma, "trang_thai": "đã có"}); continue
        for l in range(lai + 1):
            try: m = san_xuat.lam(y, o); ghi(f, y); so.append({"ma": ma, "trang_thai": m["trang_thai"], "diem": m["diem"], "giay": m["giay"], "lan": l + 1}); hong += m["trang_thai"] in ("HOLD", "CHƯA ĐẠT"); break
            except LoiStudio as e:
                print(f"lần {l + 1}, {ma}: {e}", flush=True); nang = e.cong_doan in ("yêu cầu", "kỳ phổ", "lời bình", "timeline", "thế cờ")          # lỗi nội dung thì chạy lại cũng thế, dừng luôn
                if nang or l == lai: so.append({"ma": ma, "trang_thai": "LỖI", "cong_doan": e.cong_doan, "ly_do": str(e)}); hong += 1; break
                time.sleep(3 * (l + 1))
    ghi(ra / f"so-loat{'-' + manh.replace('/', '-') if manh else ''}.json", {"ten": yc.get("ten"), "video": so, "hong": hong}); [print(f"{x['trang_thai']:16} {x.get('diem', '')} {x['ma']} {x.get('ly_do', '')}") for x in so]; return hong


def do_hieu_suat(tep):
    """Đo thật: dựng 10 giây và 60 giây hình ở cả hai khổ, ghi thời gian, RAM, CPU, dung lượng."""
    import os
    import platform
    import shutil

    from . import dung_hinh
    ra = CACHE / "do"; shutil.rmtree(ra, ignore_errors=True); kq = []; v = Van(*tim("AMS1889_LASBAU")); pt = phan_tich.phan_tich(v, "deep")
    for kho in ("ngang", "doc"):
        for giay in (10, 60):
            n = min(len(v.nuoc), int(giay / .8) - 1); k = san_xuat.KHO[kho]; tl = {"kho": kho, "w": k["w"], "h": k["h"], "fps": 30, "tieu_de": "Đo hiệu suất", "phong_cach": "kiem-hiep", "mo": .25, "dong": .5, "tong": giay, "khung": giay * 30, "van": [v.id], "cau": [], "dau": [], "hieu_ung": [{"ten": "bui-muc", "o": v.nuoc[i].den, "t0": .6 + i * .8, "t1": 1.2 + i * .8, "hat": i} for i in range(n)], "may_quay": [{"t": 2, "o": [(4, 4)], "ti_le": 1.1}, {"t": giay - 3, "ti_le": 1}], "hud": [], "tieng": [], "pha": [{"t0": 0, "loai": "chinh", "van": 0, "tu_the": 0, "nuoc": [{"luot": i + 1, "t0": .3 + i * .8, "t1": .7 + i * .8} for i in range(n)]}]}
            a = resource.getrusage(resource.RUSAGE_CHILDREN); t = time.time(); r = dung_hinh.dung(tl, [v], [pt], ra / f"{kho}-{giay}", in_ra=lambda *x, **y: None); t = time.time() - t; b = resource.getrusage(resource.RUSAGE_CHILDREN); cpu = b.ru_utime + b.ru_stime - a.ru_utime - a.ru_stime; kq.append({"kho": kho, "giay_hinh": giay, "giay_dung": round(t, 1), "khung_moi_giay": round(giay * 30 / t, 1), "nhanh_hon_thoi_gian_thuc": round(giay / t, 2), "ram_mb_moi_tien_trinh": r["ram_mb_moi_tien_trinh"], "tien_trinh": r["tien_trinh"], "cpu_phan_tram": round(100 * cpu / t), "mb": round((ra / f"{kho}-{giay}/hinh.mp4").stat().st_size / 1e6, 1)})
    d = {"may": {"cpu": platform.processor() or platform.machine(), "nhan": os.cpu_count(), "gpu": "không dùng"}, "cach_do": "studio do: chỉ tính khâu dựng hình và nén H.264, 1080p 30 fps, mức 'chuan'", "ket_qua": kq}; ghi(tep, d); shutil.rmtree(ra, ignore_errors=True); return d
