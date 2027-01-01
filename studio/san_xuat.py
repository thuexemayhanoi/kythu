"""Dây chuyền làm một video từ kỳ phổ tới bộ 11 tệp. Mỗi công đoạn có dấu vân tay đầu vào: chạy lại thì bỏ qua phần đã xong."""
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

from . import GOC, PHIEN_BAN, LoiStudio, am_thanh, anh_bia, cau_hinh, dao_dien, doc, don_the, dung_hinh, ghi, giong_khop, kenh, kiem, loi_binh, phan_tich, seo, tu_soan
from .van import MON, Van, tim

KIEU_CU = {"dai-8-15": "dai-12-40", "dai-15-30": "dai-12-40", "dai-30-60": "dai-40-60", "ca-van": "dai-12-40"}          # bỏ ngày 01/01/2027 theo lệnh chủ kênh: mỗi ván một phim trọn vẹn
KIEU = cau_hinh("kieu"); KHO = cau_hinh("kho"); TEP = ["video.mp4", "subtitle.srt", "thumbnail.jpg", "seo.json", "commentary.txt", "timeline.json", "analysis.json", "moves.json", "qa-report.json", "manifest.json", "contact-sheet.jpg"]
MAC_DINH = {"clip": None, "mon": None, "kieu": "shorts-50-59", "kho": None, "fps": 30, "chat_luong": "chuan", "phong_cach": "kiem-hiep", "muc": None, "kich_ban": None, "tu_viet": False, "luot": None, "giay": None, "tien_trinh": None, "giong": "kenh", "qa": "day-du", "intro": None}


def ma_video(yc): return "_".join([*([yc["clip"]] if yc.get("clip") else [v.replace(":", "-") for v in yc["van"][:2]]), *([f"va-{len(yc['van']) - 2}"] if len(yc["van"]) > 2 and not yc.get("clip") else []), yc["kieu"], yc["kho"]] + ([f"{yc['fps']}fps"] if yc["fps"] != 30 else []))


def hoan_chinh(yc):
    """Điền mặc định, kiểm tra từng lựa chọn, báo lỗi rõ ràng trước khi tốn máy."""
    yc = {k: v for k, v in yc.items() if v not in (None, "")}; y = MAC_DINH | (kenh.yeu_cau(yc["clip"]) if yc.get("clip") else {}) | yc          # mã clip điền sẵn ván, kiểu, kịch bản; ghi gì thêm thì cái ghi thêm thắng
    if not y.get("van"): raise LoiStudio("yêu cầu", "thiếu mã ván hoặc mã clip")
    y["van"] = [y["van"]] if isinstance(y["van"], str) else list(y["van"])
    if y["kieu"] in KIEU_CU: raise LoiStudio("yêu cầu", f"kiểu {y['kieu']} đã bỏ. Mỗi ván trọn vẹn là một phim dài, không chia phần, không gộp ván: dùng {KIEU_CU[y['kieu']]}")
    if y["kieu"] not in KIEU or y["kieu"][0] == "_": raise LoiStudio("yêu cầu", f"kiểu {y['kieu']!r} không có; chọn: {', '.join(k for k in KIEU if k[0] != '_')}")
    k = KIEU[y["kieu"]]; y["kho"] = y["kho"] or k["kho"]; y["muc"] = y["muc"] or k["muc"]; y["fps"] = int(y["fps"])
    if y["kho"] not in KHO or y["kho"][0] == "_": raise LoiStudio("yêu cầu", f"khổ {y['kho']!r} không có")
    if y["fps"] not in (24, 25, 30, 50, 60): raise LoiStudio("yêu cầu", "fps chỉ nhận 24, 25, 30, 50, 60")
    if y["muc"] not in phan_tich.MUC: raise LoiStudio("yêu cầu", f"mức phân tích {y['muc']!r} không có")
    if y["chat_luong"] not in dung_hinh.CHAT_LUONG: raise LoiStudio("yêu cầu", f"chất lượng {y['chat_luong']!r} không có")
    if y["giong"] != "khong" and y["giong"] not in doc(GOC / "giong/cau-hinh.json")["giong"]: raise LoiStudio("yêu cầu", f"giọng {y['giong']!r} không có trong giong/cau-hinh.json")
    if y["intro"] in (True, "co") and not (k.get("intro") and y["kho"] == "ngang"): raise LoiStudio("yêu cầu", "intro chỉ dùng cho phim dài khổ ngang, Shorts vào thẳng ván cờ")
    if y["intro"] in (False, "khong") and k.get("intro") and y["kho"] == "ngang": raise LoiStudio("yêu cầu", "phim dài bắt buộc có intro. Cần bản không intro để xem thử thì lấy video.mp4, máy luôn giữ lại tệp đó")
    y["intro"] = bool(k.get("intro")) and y["kho"] == "ngang" if y["intro"] in (None, "theo-kieu") else y["intro"] in (True, "co")          # chủ kênh chốt 01/01/2027: phim dài bắt buộc có intro, Shorts không có
    if y["qa"] not in ("day-du", "nhanh"): raise LoiStudio("yêu cầu", "chế độ QA chỉ có day-du và nhanh")
    if len(y["van"]) > 1 and not k.get("nhieu_van") and not y["clip"]: raise LoiStudio("yêu cầu", f"kiểu {y['kieu']} chỉ nhận một ván")
    return y


def _tep_loi(yc): return GOC / yc["kich_ban"] if yc["kich_ban"] else loi_binh.KB / f"{yc['van'][0].replace(':', '-')}{'-dai' * bool(KIEU[yc['kieu']].get('tron_van'))}.txt"          # phim dài có kịch bản riêng: <mã ván>-dai.txt


def dau_vao(yc):
    """Dấu của thứ người viết đưa vào: kịch bản, nước đi và dòng trong bảng kênh. Sửa một trong ba thì video cũ không còn là bản mới nhất, kể cả khi đã PASS."""
    kb = _tep_loi(yc); v = [Van(*tim(x, yc["mon"])).v for x in yc["van"]]; h = hashlib.sha256(kb.read_bytes() if kb.exists() and not yc["tu_viet"] else b"")
    h.update(json.dumps([[x.get("fen"), x.get("giai"), x.get("ben"), x["nuoc"]] for x in v] + [kenh.dau_de(yc["clip"]) if yc.get("clip") else {}], ensure_ascii=False, sort_keys=True).encode()); return h.hexdigest()[:16]


def lam(yc, ra=None, in_ra=print):
    """Làm trọn một video. Trả manifest."""
    yc = hoan_chinh(yc); ma = ma_video(yc); ra = Path(ra or GOC / "ra" / ma); ra.mkdir(parents=True, exist_ok=True); bat_dau = time.time(); do = {}; k = KIEU[yc["kieu"]]
    def buoc(ten, ham):
        t = time.time(); in_ra(f"[{ten}]", flush=True)
        try: x = ham()
        except LoiStudio: raise
        except Exception as e:
            import traceback
            f = traceback.extract_tb(e.__traceback__)[-1]; raise LoiStudio(ten, f"{type(e).__name__}: {e} ({Path(f.filename).name} dòng {f.lineno})") from e
        do[ten] = round(time.time() - t, 1); return x
    vans = buoc("kỳ phổ", lambda: [Van(*tim(v, yc["mon"])) for v in yc["van"]])
    if yc["mon"] and any(v.mon != yc["mon"] for v in vans): raise LoiStudio("kỳ phổ", f"mã trận không thuộc môn {yc['mon']}")
    if len({v.mon for v in vans}) > 1: raise LoiStudio("kỳ phổ", "một video chỉ gồm một môn cờ")
    pts = buoc("phân tích", lambda: [phan_tich.phan_tich(v, yc["muc"]) for v in vans]); ds, dau, diem = buoc("lời bình", lambda: _loi(yc, k, vans, pts, ra)); ghi(ra / "lam/nhac-may.json", diem["nhac_may"])
    for d in diem["nhac_may"]["viet_lai"]: in_ra(f"  viết lại {d['id']}: {d['cu']} -> {d['moi']}", flush=True)
    tieng = buoc("giọng đọc", lambda: giong_khop.thu(ds, ra / "lam", yc["giong"])); w, h = KHO[yc["kho"]]["w"], KHO[yc["kho"]]["h"]; ch = {"kho": yc["kho"], "w": w, "h": h, "fps": yc["fps"], "tieu_de": dau.get("tieu_de") or MON[vans[0].mon], "phong_cach": yc["phong_cach"], "ca_van": k.get("ca_van")}
    k.get("tron_van") and _tron_van(ds, vans[0], yc["kieu"])
    dd = dao_dien.DaoDien(vans, pts, ds, tieng, ch); tl = buoc("timeline", dd.lap); a, b = k["giay"]
    if not a <= tl["tong"] <= b: raise LoiStudio("timeline", f"video dài {tl['tong']:.1f} giây, kiểu {yc['kieu']} cần {a} tới {b}. Thêm hoặc bớt câu trong kịch bản, không ép tốc độ đọc")
    if tl["tong"] > 420: _the_dai(tl, vans, dau)
    hinh = buoc("dựng hình", lambda: dung_hinh.dung(tl, vans, pts, ra / "lam", yc["chat_luong"], yc["tien_trinh"], in_ra=in_ra)); am = buoc("âm thanh", lambda: am_thanh.tron(tl, ra / "lam", dung_hinh.GD["phong_cach"][yc["phong_cach"]]["nhac"])); ghi(ra / "lam/am-thanh.json", am); buoc("ghép", lambda: am_thanh.ghep(ra / "lam/hinh.mp4", ra / "lam/tieng.wav", ra / "video.mp4"))
    giong_khop.ghi_srt(tl["cau"], ra / "subtitle.srt"); (ra / "commentary.txt").write_text("".join(f"{c['cau']}\n" for c in tl["cau"]), "utf-8"); iv = int(dau.get("bia_van", 0)); i = int(dau.get("bia_luot") or 0) or _noi_bat(dd, iv, tl); dons = dd.don[iv].get(i, [])
    buoc("ảnh bìa", lambda: anh_bia.ve_bia(vans[iv], i, dons, dau.get("bia", tl["tieu_de"]), " " if dau.get("bia_phu") == "-" else dau.get("bia_phu") or _phu(vans[iv]), ra / "thumbnail.jpg", w > h)); ghi(ra / "seo.json", seo.viet(vans, tl, dau, [d["don"] for c in tl["cau"] for d in dd.don[tl["van"].index(c["van"])].get(c["luot"], [])], yc["kieu"]))
    ghi(ra / "analysis.json", pts[0] if len(pts) == 1 else {"v": "phan-tich-nhieu-1", "van": pts}); ghi(ra / "moves.json", vans[0].cong_khai() if len(vans) == 1 else {"v": "moves-nhieu-1", "van": [v.cong_khai() for v in vans]}); ghi(ra / "timeline.json", _cong_khai(tl)); ghi(ra / "lam/timeline-day-du.json", tl); buoc("ảnh tổng hợp", lambda: to_anh(ra / "video.mp4", tl, ra / "contact-sheet.jpg"))
    yc["qa"] == "day-du" and yc["giong"] != "khong" and buoc("nghe lại", lambda: _nghe_lai(ra))
    qa = buoc("QA", lambda: kiem.kiem(ra, tl, vans, pts, dd, ds, diem, yc)); m = {"v": "manifest-1", "studio": PHIEN_BAN, "ma": ma, "mon": vans[0].mon, "van": yc["van"], "kieu": yc["kieu"], "kho": yc["kho"], "kich_thuoc": f"{w}x{h}", "fps": yc["fps"], "giay": tl["tong"], "chat_luong": yc["chat_luong"], "phong_cach": yc["phong_cach"], "tieu_de": tl["tieu_de"], "phan_tich": [p.get("may") for p in pts], "loi": "viết tay" if dau.get("viet_tay") else "máy tự viết", "trang_thai": qa["trang_thai"], "diem": qa["tong"], "hold": qa["hold"],
         "hieu_suat": {"giay_moi_cong_doan": do, "tong_giay": round(time.time() - bat_dau, 1), "dung_hinh": hinh}, "am_thanh": am, "van_tay": dung_hinh.dau_van_tay(tl), "dau_vao": dau_vao(yc), "tep": {t: {"byte": (ra / t).stat().st_size, "sha256": hashlib.sha256((ra / t).read_bytes()).hexdigest()} for t in TEP if t != "manifest.json" and (ra / t).exists()}}
    if yc["intro"]: from . import mo_dau; buoc("gắn intro", lambda: (ghi(ra / "manifest.json", m), mo_dau.gan_video(ra))); m["ban_dang"] = "ban-dang.mp4"          # video.mp4 đã chấm giữ nguyên, bản để đăng là tệp riêng
    buoc("bộ SEO", lambda: _du_seo(ra, m)); ghi(ra / "manifest.json", m); in_ra(f"{qa['trang_thai']} {qa['tong']} điểm, {tl['tong']:.1f} giây hình, làm trong {m['hieu_suat']['tong_giay']:.0f} giây: {ra}"); return m


def _tron_van(ds, van, kieu):
    """Phim dài là trọn một ván: lời đi từ thế đầu tới nước cuối, không nhảy cóc quá 12 nước (quá mức đó bàn cờ phải cắt cảnh, người xem mất nước)."""
    L = len(van.nuoc); moc = [0, *(c["luot"] for c in ds)]; ho = [(a, b) for a, b in zip(moc, moc[1:]) if b - a > 12]
    if ho: raise LoiStudio("phim trọn ván", f"lời nhảy từ nước {ho[0][0]} tới nước {ho[0][1]}. Phim dài phải đi đủ mọi nước, thêm câu ở khoảng này")
    if moc[-1] != L: raise LoiStudio("phim trọn ván", f"lời dừng ở nước {moc[-1]}, ván có {L} nước. Một ván là một phim, không để dành phần sau")
    if L < (n := KIEU[kieu].get("tu_nuoc", 0)): raise LoiStudio("phim trọn ván", f"ván chỉ có {L} nước, kiểu {kieu} dành cho ván từ {n} nước. Dùng dai-12-40")


def _du_seo(ra, m):
    """Chủ kênh chốt 01/01/2027: video nào cũng phải kèm SRT, JPG và JSON SEO. Thiếu hay sai thì không có manifest, tức là chưa xong."""
    ghi(ra / "manifest.json", m)
    if loi := seo.kiem_bo(ra): (ra / "manifest.json").unlink(); raise LoiStudio("bộ SEO", "; ".join(loi[:4]))


def _nghe_lai(ra):
    """Cho máy nhận tiếng nói nghe lại video nếu đã cài và lời hay tiếng vừa đổi. Bước phụ: máy nghe hỏng thì QA thiếu 1 điểm, không chặn video."""
    may = GOC / ".cache/nghe/venv/bin/python"; f = ra / "lam/nghe-lai.json"; vt = hashlib.sha256((ra / "lam/tieng.wav").read_bytes() + (ra / "commentary.txt").read_bytes()).hexdigest()[:16]
    if f.exists() and doc(f).get("van_tay") == vt: return
    f.unlink(missing_ok=True)
    if may.exists() and not subprocess.run([str(may), str(GOC / "studio/nghe_lai.py"), str(ra)], capture_output=True).returncode and f.exists(): ghi(f, doc(f) | {"van_tay": vt})


def _loi(yc, k, vans, pts, ra):
    kb = _tep_loi(yc); dung_tay = not yc["tu_viet"] and kb.exists() and (yc["kich_ban"] or yc["kieu"] == "shorts-50-59" or k.get("tron_van"))
    if dung_tay: ds, dau = loi_binh.doc_kich_ban(kb, vans); dau["viet_tay"] = True
    elif yc["kieu"] == "giai-do": ds, dau = tu_soan.giai_do(vans[0], pts[0], yc["luot"])
    elif yc["kieu"] == "phan-tich-the": ds, dau = tu_soan.phan_tich_the(vans[0], pts[0], yc["luot"])
    elif yc["kieu"] == "tuyen-tap": ds, dau = tu_soan.tuyen_tap(vans, pts)
    else:
        dich = float(yc["giay"] or k["dich"] or min(k["giay"][1] * .95, max(k["giay"][0] * 1.12, 9 * len(vans[0].nuoc)))); ten = [n["ten"] for n in dung_hinh.GD["nhan_vat"][vans[0].mon]]; ds, diem = loi_binh.tu_viet(vans, pts, ra / "lam", yc["kieu"], dich, ten=ten); diem["nhac_may"] = loi_binh.cong_nhac_may(ds, vans, pts, _loai(k)); dau = _tu_bang(yc, {"tieu_de": _ten_tap(vans[0], pts[0])}, False); diem["lo_quan_up"] = loi_binh.lo_quan_up(ds, vans); return ds, dau, diem
    dau = _tu_bang(yc, dau, dung_tay); nm = loi_binh.cong_nhac_may(ds, vans, pts, _loai(k))          # trước khi thu giọng
    if sai := loi_binh.kiem_bien(ds, vans): raise LoiStudio("biến minh họa", "; ".join(sai[:3]))
    if dung_tay and (sai := loi_binh.noi_qua(ds, vans, pts)): raise LoiStudio("lời bình", "câu nói sai với bàn cờ. " + "; ".join(sai[:3]))
    if any(v.ghi_chu and "một nguồn" in str(v.ghi_chu).lower() for v in vans): dau["mot_nguon"] = True
    return ds, dau, (loi_binh.cham(ds, vans, pts, ra / "lam", _loai(k)) if dung_tay else {"tu_soan": True, "lo_quan_up": loi_binh.lo_quan_up(ds, vans)}) | {"nhac_may": nm}


def _loai(k): return "shorts" if k["giay"][1] <= 60 else "dai"          # mức nhắc máy theo độ dài video


def _tu_bang(yc, dau, tay):
    """Tên tập, tiêu đề, chữ bìa, từ khóa lấy từ bảng kênh. Kịch bản tay ghi dòng @ nào thì giữ dòng đó; lời máy thì theo bảng."""
    b = kenh.dau_de(yc["clip"]) if yc.get("clip") else {}; return b | dau if tay else dau | b


def _ten_tap(van, pt):
    """Tên tập tự đặt theo đòn thật trong ván."""
    ten = {"chieu-het": "Nhất Chiêu Định Càn Khôn", "phan-sat": "Nghịch Mệnh Phản Sát", "xuat-sac": "Xả Thân Phá Trận", "song-phao": "Song Pháo Rền Non", "song-xe": "Song Xa Khép Lưới", "ma-ngoa-tao": "Ngọa Mã Trong Đêm", "lat-manh": "Kỳ Binh Xuất Thế", "xien": "Một Mũi Hai Đích", "don-doi": "Một Gươm Hai Ngả", "phong-cap": "Tiểu Tốt Hóa Long"}; dem = {}
    for i in range(1, len(van.nuoc) + 1):
        for d in don_the.nhan_don(van, i, pt if pt.get("may") else None): dem[d["don"]] = dem.get(d["don"], 0) + 1
    return next((t for k, t in ten.items() if k in dem), {"co-vua": "Tây Vực Tranh Hùng", "co-tuong": "Sông Hồ Dậy Sóng", "co-up": "Thiên Diện Loạn Chiến"}[van.mon])


def _noi_bat(dd, iv, tl):
    diem = {"chieu-het": 6, "xuat-sac": 5, "don-doi": 3, "lat-manh": 3, "xien": 3, "chieu": 1}; v = dd.vans[iv]; ls = {c["luot"] for c in tl["cau"] if c["van"] == v.id and c["luot"]}; return max(sorted(ls) or [min(1, len(v.nuoc))], key=lambda i: sum(diem.get(d["don"], 0) for d in dd.don[iv].get(i, [])))


def _phu(v): return " – ".join(v.ben) if v.ben else MON[v.mon]


def _the_dai(tl, vans, dau):
    """Thẻ mở và thẻ kết cho video dài, nằm trong lúc giọng đọc câu mở và câu kết nên không có giây chết."""
    v = vans[0]; a, z = tl["cau"][0], tl["cau"][-1]; tl["the"] = [{"t0": 0, "t1": min(a["cuoi"], 6.5), "dong": [tl["tieu_de"], _phu(v), v.giai or MON[v.mon]]}, {"t0": max(z["dau"], tl["tong"] - 6), "t1": tl["tong"], "dong": [cau_hinh("kenh")["ten"], "Hẹn gặp lại ở ván sau", cau_hinh("kenh")["dia_chi"]]}]


def _cong_khai(tl):
    """Bản timeline đưa ra ngoài: bỏ đường dẫn tệp trong máy."""
    x = json.loads(json.dumps(tl, ensure_ascii=False)); [c.pop("tep", None) for c in x["cau"]]; return x


def to_anh(video, tl, tep, n=15):
    """Ảnh tổng hợp: 15 khung lấy từ chính video thành phẩm, ưu tiên lúc nước đi vừa xong, có ghi giây."""
    from PIL import Image, ImageDraw

    from . import hud
    moc = sorted({round(min(x.get("tl1", x["t1"]) + .25, tl["tong"] - .1), 2) for p in tl["pha"] for x in p["nuoc"]} | {.8, round(tl["tong"] - 1.2, 2)}); chon = [moc[round(i * (len(moc) - 1) / (n - 1))] for i in range(n)] if len(moc) >= n else sorted(set(moc) | {round(tl["tong"] * (i + .5) / n, 2) for i in range(n - len(moc))})[:n]; doc_ = tl["h"] > tl["w"]; w, h = (270, 480) if doc_ else (480, 270); cot = 5; hang = (len(chon) + cot - 1) // cot; to = Image.new("RGB", (cot * w, hang * (h + 26)), (14, 14, 18)); g = ImageDraw.Draw(to)
    for i, t in enumerate(chon):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(r) == w * h * 3: to.paste(Image.frombytes("RGB", (w, h), r), ((i % cot) * w, (i // cot) * (h + 26)))
        g.text(((i % cot) * w + 8, (i // cot) * (h + 26) + h + 13), f"{int(t) // 60}:{t % 60:04.1f}", font=hud.B(9), fill=(222, 206, 170), anchor="lm")
    to.save(tep, quality=90)


def don(ra):
    """Xóa phần làm dở, giữ 11 tệp thành phẩm."""
    shutil.rmtree(Path(ra) / "lam", ignore_errors=True)
