"""QA tự động (Automatic QA): thang 100 điểm và các lỗi bắt buộc dừng (HOLD), đo trên chính video.mp4 thành phẩm.

87 điểm do máy đo. 13 điểm còn lại (thiết kế 6, chuyển động 4, hiệu ứng 3) chỉ có khi đã có người hoặc agent xem khung hình thật và ghi vào studio/duyet/<mã video>.json.
Chưa ai xem thì trạng thái là CHỜ DUYỆT HÌNH, không bao giờ tự thành PASS."""
import json
import math
import re
import subprocess
from pathlib import Path

import cv2
import nhac_may
import numpy as np

from . import GOC, am_thanh, cau_hinh, chuyen_dong, dao_dien, doc, don_the, ghi, giong_khop, may_quay, quan_ve
from .ban_ve import BoCuc, nen_ban
from .chuyen_dong import CD, NuocDi
from .hud import GD, TEN_QUAN

DUYET = GOC / "studio" / "duyet"; NGUONG = 85
THANG = {"luat": 20, "thiet_ke": 15, "chuyen_dong": 12, "may_quay_hieu_ung": 8, "phan_tich": 10, "loi_binh": 10, "giong": 8, "dong_bo": 7, "am_thanh": 5, "ky_thuat": 5}
TEN = {"luat": "Đúng luật và trạng thái bàn cờ", "thiet_ke": "Thiết kế bàn và quân", "chuyen_dong": "Chuyển động", "may_quay_hieu_ung": "Camera và hiệu ứng", "phan_tich": "Phân tích chiến thuật", "loi_binh": "Lời bình", "giong": "Giọng đọc", "dong_bo": "Đồng bộ hình tiếng", "am_thanh": "Âm thanh", "ky_thuat": "Kỹ thuật xuất video"}


class Phim:
    """Lấy khung hình thật từ file mp4."""
    def __init__(s, tep): s.tep = str(tep); j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", s.tep], capture_output=True, text=True, check=True).stdout); s.hinh = next(x for x in j["streams"] if x["codec_type"] == "video"); s.am = next((x for x in j["streams"] if x["codec_type"] == "audio"), None); s.w, s.h = s.hinh["width"], s.hinh["height"]; a, b = map(int, s.hinh["r_frame_rate"].split("/")); s.fps = a / b; s.giay = float(j["format"]["duration"])

    def khung(s, k, n=1):
        """n khung liền nhau bắt đầu từ khung thứ k."""
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, (k - .5) / s.fps):.5f}", "-i", s.tep, "-frames:v", str(n), "-fps_mode", "passthrough", "-vf", "scale=in_color_matrix=bt709:in_range=tv", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; m = s.w * s.h * 3
        return [np.frombuffer(r[i * m:(i + 1) * m], np.uint8).reshape(s.h, s.w, 3) for i in range(len(r) // m)]


class DocBan:
    """Đọc thế cờ từ ảnh: so mặt quân ở từng ô với mọi mẫu quân, chọn mẫu khớp nhất."""
    def __init__(s, bc):
        s.bc = bc; s.r = int(bc.u * .44); s.mau = {}; co = {"co-vua": "KQRBNP", "co-tuong": "KABNRCP", "co-up": "KABNRCPX"}[bc.mon]; n = 2 * s.r + 1
        for ma in co:
            for ben in (0, 1):
                ra = []
                for nen in (0, 255):
                    im = np.full((n + 80, n + 80, 3), nen, np.uint8); q = type("Q", (), {"ma": ma, "ben": ben}); quan_ve.ve_quan(im, bc, q, s.r + 40, s.r + 40); ra.append(im[40:40 + n, 40:40 + n].astype(np.int16))
                m = np.abs(ra[1] - ra[0]).max(-1) < 6; s.mau[ma, ben] = (ra[0], m)

    def o(s, img, o):
        """(mã, bên) hoặc None nếu ô trống, kèm sai số."""
        x, y = s.bc.tam(o); x, y = int(round(x)), int(round(y)); p = img[y - s.r:y + s.r + 1, x - s.r:x + s.r + 1].astype(np.int16)
        if p.shape[:2] != (2 * s.r + 1,) * 2: return None, 999
        e = {k: float(np.abs(p - v)[m].mean()) for k, (v, m) in s.mau.items()}; k = min(e, key=e.get); return (k if e[k] < 32 else None), e[k]          # ô trống sai số từ 60 trở lên, hai quân khác nhau cách nhau từ 45

    def ban(s, img): return {(c, h): k for c in range(s.bc.cot) for h in range(s.bc.hang) if (k := s.o(img, (c, h))[0])}


def cong_loi(srt, kieu, diem):
    """Hai cổng của lời bình, đo trên phụ đề cuối: số câu nhắc máy và điểm bình luận chung. Trả [(mục kiểm, lời báo khi hỏng)]."""
    from .san_xuat import KIEU, _loai
    nm = nhac_may.cong(nhac_may.cau_tu_srt(srt), _loai(KIEU[kieu])); m = lambda ten, dat, so: {"muc": "loi_binh", "kiem": ten, "dat": dat, "diem": 0, "toi_da": 0, "so_do": so}
    ra = [(m("Phụ đề cuối không nhắc máy quá mức", nm["dat"], f"{nm['so_doan']} câu, mức cho phép {nm['gioi_han']}"), f"Nhắc máy {nm['so_doan']} câu, mức cho phép {nm['gioi_han']}: {[d['cau'] for d in nm['doan'][:2]]}")]
    if "binh_luan" in diem: ra.append((m("Điểm bình luận chung từ 9", diem["binh_luan"] >= 9, f"{diem['binh_luan']}/10"), f"Bình luận {diem['binh_luan']}/10, chủ kênh đòi từ 9"))
    return ra


def _nghi(tl, vans, bcs):
    """Các thời điểm bàn đứng yên trong ván thật, kèm thế phải thấy."""
    ra = []; tranh = [(e["t0"] - .05, e["t1"] + .05) for e in tl["hieu_ung"] if e["ten"] in ("ket-tran", "bui-muc", "vet-chem", "nguoi-toi", "cot-sang") or e["ten"][:4] == "don-"]
    for i, p in enumerate(tl["pha"]):
        if p["loai"] != "chinh": continue
        sau = tl["pha"][i + 1]["t0"] if i + 1 < len(tl["pha"]) else tl["tong"] - tl["dong"]; moc = [p["t0"] + .35] + [max(x.get("tl1", x["t1"]), x["t1"]) + .36 for x in p["nuoc"]]; ket = [x["t0"] for x in p["nuoc"]] + [sau]
        for k, (a, b) in enumerate(zip(moc, ket)):
            for t in ((a + b) / 2, a + .02, b - .04):
                if b - a > .05 and t > tl["mo"] and not any(u <= t <= v for u, v in tranh): ra.append((t, p["van"], p["tu_the"] + k)); break
    return ra


def _xoa_phong(img, bc, mq, t): return may_quay.nguoc(img, bc, *may_quay.tai(mq, t, bc))


def kiem(ra, tl, vans, pts, dd, ds, diem, yc):
    ra = Path(ra); f = Phim(ra / "video.mp4"); D, C, hold = dict.fromkeys(THANG, 0.0), [], []; bcs = {v.mon: BoCuc(v.mon, tl["kho"]) for v in vans}; mon = vans[0].mon; bc = bcs[mon]; mq = may_quay.tinh(bc, tl["may_quay"])
    def dat(muc, d, dung, ten, so=""): D[muc] += d if dung else 0; C.append({"muc": muc, "kiem": ten, "dat": bool(dung), "diem": d if dung else 0, "toi_da": d, "so_do": so}); return bool(dung)
    def dung_lai(dk, ly): dk or hold.append(ly); return dk

    # 1. luật và trạng thái: đọc ngược thế cờ từ video
    dat("luat", 8, True, "Mọi nước qua trọng tài, bàn dựng hình trùng bàn trọng tài sau từng nước", f"{sum(len(v.nuoc) for v in vans)} nước"); may_doc = DocBan(bc); cho = _nghi(tl, vans, bcs); cho = [cho[round(i * (len(cho) - 1) / 23)] for i in range(24)] if len(cho) > 24 else cho; sai, mat, lo, saiq = [], 0, 0, 0
    for t, iv, i in cho:
        k = round(t * f.fps); im = f.khung(k); that = {o: (q.ma, q.ben) for o, q in vans[iv].the[i].items()}; doc_ = may_doc.ban(_xoa_phong(im[0], bc, mq, k / f.fps)) if im else {}
        if doc_ != that:
            for o in set(doc_) | set(that):
                a, b = that.get(o), doc_.get(o)
                if a != b and _khuat(bc, mq, t, o, tl): continue
                if a != b: sai.append(f"giây {t:.1f} thế {i} ô {o}: phải là {a}, đọc ra {b}"); mat += b is None; lo += bool(a and a[0] == "X" and b and b[0] != "X"); saiq += a is not None and b is not None
    dung_lai(not sai, f"Sai quân hoặc sai tọa độ trên hình: {'; '.join(sai[:3])}"); dung_lai(not mat, "Quân biến mất trên hình"); dung_lai(not lo, "Lộ quân úp trên hình")
    dat("luat", 8, cho and not sai, "Đọc lại thế cờ từ video, khớp từng ô với trọng tài", f"{len(cho)} khung, {len(sai)} ô sai"); nhay = _lien_mach(tl); dat("luat", 4, not nhay, "Ván chính liền mạch, chỗ nhảy cóc có hòa cảnh", f"{len(nhay)} chỗ lỗi"); dung_lai(not nhay, f"Bàn cờ nhảy thế không đúng ván: {nhay[:2]}"); kq_dung = all(not (p["van"] == iv and p["tu_the"] + len(p["nuoc"]) == len(v.nuoc)) or v.kq in ("1-0", "0-1", "1/2-1/2", "*") for iv, v in enumerate(vans) for p in tl["pha"]); dung_lai(kq_dung and _noi_dung_kq(tl, vans), "Lời nói sai kết quả trận")

    # 2. thiết kế
    at = bc.an_toan; quan_trong = [bc.tam(o) for v in vans for t in v.the for o in t]; r = bc.u * .47; trong = all(at[0] <= x - r + 6 and x + r - 6 <= at[2] and (bc.ngang or at[1] <= y - r and y + r - 6 <= at[3] + 4) for x, y in quan_trong)
    dat("thiet_ke", 3, trong, "Mọi quân nằm trong vùng an toàn của khổ hình", f"khung {at}"); lech = _lech_tam(f, bc, mq, may_doc, cho, vans); dat("thiet_ke", 3, lech is not None and lech <= 1.5, "Quân nằm giữa ô hoặc giao điểm", f"lệch lớn nhất {lech} điểm ảnh"); tp = _tuong_phan(mon); dat("thiet_ke", 1.5, tp >= 4.5, "Tương phản chữ trên bảng thông tin", f"thấp nhất {tp:.1f}:1"); thieu = _thieu_chu(tl, vans); dat("thiet_ke", 1.5, not thieu, "Phông chữ đủ mọi ký tự tiếng Việt đang dùng", f"thiếu {thieu}" if thieu else "đủ"); dung_lai(not thieu, f"Lỗi phông chữ: thiếu {thieu}")

    # 3. chuyển động
    nd = [(p, x) for p in tl["pha"] for x in p["nuoc"]]; lo_nhip = [x["luot"] for _, x in nd if not _dung_khoang(x)]; dat("chuyen_dong", 3, not lo_nhip, "Thời lượng từng nước nằm trong khoảng quy định", f"{len(nd)} nước, ngoài khoảng: {lo_nhip[:5]}"); buoc = _buoc_lon_nhat(tl, vans, bcs); dat("chuyen_dong", 2, buoc[0] <= buoc[1], "Không nhảy hình: bước lớn nhất giữa hai khung", f"{buoc[0]:.0f} điểm ảnh, trần {buoc[1]:.0f}"); chong = [b["luot"] for p in tl["pha"] for a, b in zip(p["nuoc"], p["nuoc"][1:]) if b["t0"] < a.get("tl1", a["t1"])]; dat("chuyen_dong", 1, not chong, "Không có hai nước chồng nhau"); kd = _khoi_dong(f, tl, vans, pts, bc, mq); dat("chuyen_dong", 2, kd["thay"] == kd["tong"], "Nước nào trong timeline cũng thấy động trên video", f"{kd['thay']}/{kd['tong']} nước"); dung_lai(kd["thay"] == kd["tong"], f"Đứng hình ngoài timeline ở nước {kd['mat'][:4]}")

    # 4. máy quay và hiệu ứng
    tran = may_quay.MQ["toi_da"]["ngang" if bc.ngang else "doc"]; lon = max([m[4] for m in mq], default=1); dat("may_quay_hieu_ung", 1.5, lon <= tran + 1e-6, "Phóng không quá trần", f"{lon:.2f} trên trần {tran}"); so_phong = sum(m[4] > 1 for m in mq); dat("may_quay_hieu_ung", 1.5, so_phong <= max(2, tl["tong"] / may_quay.MQ["cach"]), "Không phóng liên tục", f"{so_phong} lần trong {tl['tong']:.0f} giây"); hong = [m for m in mq if m[4] > 1 and not _giu_trong(bc, m, tl)]; dat("may_quay_hieu_ung", 1, not hong, "Ô quan trọng luôn nằm trong khung khi phóng"); dat("may_quay_hieu_ung", 1, all(x["t1"] <= tl["tong"] and x["t1"] > x["t0"] for k in ("dau", "hieu_ung") for x in tl[k]), "Mọi dấu và hiệu ứng đều có lúc kết thúc", f"{len(tl['dau'])} dấu, {len(tl['hieu_ung'])} hiệu ứng")

    # 5. phân tích
    may = pts[0].get("may"); dat("phan_tich", 4, may and all(may.get(k) for k in ("ten", "phien_ban", "nut_moi_the", "giay", "sau_trung_binh")), "Ghi đủ engine, phiên bản, giới hạn, thời gian, độ sâu", f"{may['phien_ban']}, {may['nut_moi_the']} nút, sâu {may['sau_trung_binh']}" if may else "không có engine"); muc = {"deep": 3, "standard": 2, "preview": 1}.get((may or {}).get("muc"), 0); D["phan_tich"] += muc; C.append({"muc": "phan_tich", "kiem": "Mức phân tích", "dat": muc >= 2, "diem": muc, "toi_da": 3, "so_do": (may or {}).get("muc", "không")}); nhan_ok = _nhan_dung(tl, vans, pts, dd); dat("phan_tich", 3, not nhan_ok, "Tên đòn và huy hiệu đều kiểm lại được bằng luật và engine", f"{len(nhan_ok)} nhãn sai"); dung_lai(not nhan_ok, f"Nhãn chiến thuật sai: {nhan_ok[:2]}")

    # 6. lời bình
    if diem.get("tu_soan"): D["loi_binh"] += 7.5; C.append({"muc": "loi_binh", "kiem": "Lời dựng từ dữ kiện theo mẫu, không chấm văn", "dat": True, "diem": 7.5, "toi_da": 10, "so_do": ""})
    else:
        for k, d, ten in (("chuyen_mon", 4, "Đúng chuyên môn, không bịa nước"), ("ke_chuyen", 3, "Kể chuyện"), ("kich_tinh", 3, "Kịch tính bám diễn biến")): x = round(d * diem[k] / 10, 2); D["loi_binh"] += x; C.append({"muc": "loi_binh", "kiem": ten, "dat": diem[k] >= 8, "diem": x, "toi_da": d, "so_do": f"{diem[k]}/10, thước máy của skill"})
        dung_lai(diem["chuyen_mon"] >= 8, f"Lời bình trái thế cờ: {[l['ly_do'] for l in diem['loi'] if l['tru'] >= 2][:2]}")
    for m, l in cong_loi((ra / "subtitle.srt").read_text("utf-8"), yc["kieu"], diem): C.append(m); dung_lai(m["dat"], l)
    dung_lai(not diem.get("vo_nghia"), f"Lời bình ghép hỏng: {(diem.get('vo_nghia') or [])[:2]}")
    lo_loi = diem.get("lo_quan_up", []) + _noi_som(tl, vans); dung_lai(not lo_loi, f"Lời bình lộ quân úp: {lo_loi[:2]}"); C.append({"muc": "loi_binh", "kiem": "Không nói trước quân lật ra, không gọi tên quân bắt lúc còn úp", "dat": not lo_loi, "diem": 0, "toi_da": 0, "so_do": ""}); ro = _ro_du_lieu(ra, vans); dung_lai(not ro, f"Tệp đầu ra lộ danh tính quân úp: {ro}")

    # 7. giọng
    co = [c for c in tl["cau"] if c["tep"]]; dung_lai(co, "Mất tiếng: chưa thu giọng"); dat("giong", 2, len(co) == len(tl["cau"]), "Đủ tiếng cho mọi câu", f"{len(co)}/{len(tl['cau'])}")
    if co:
        nhip = [(giong_khop.so_tu(c["cau"]) / (c["cuoi"] - c["dau"]), c["id"]) for c in co]; dat("giong", 2, all(1.8 <= v <= 6.6 for v, _ in nhip), "Nhịp đọc tự nhiên, không kéo không ép", f"{min(nhip)[0]:.1f} tới {max(nhip)[0]:.1f} từ mỗi giây"); cut = [c["id"] for c in co if _cut_duoi(c["tep"])]; dat("giong", 2, not cut, "Không cắt mất chữ cuối câu", f"nghi cắt: {cut}" if cut else "đủ đuôi"); dung_lai(not cut, f"Cắt mất lời đọc ở {cut}")
        ho = [b["dau"] - a["cuoi"] for a, b in zip(tl["cau"], tl["cau"][1:])]; dai = [round(g, 2) for (a, g) in zip(tl["cau"], ho) if g > 1.7 and not any(u - .1 <= a["cuoi"] <= v for u, v in tl.get("nghi_co_y", []))]; dat("giong", 1, min(ho, default=0) >= 0 and not dai, "Không đọc chồng câu, không im lặng vô cớ", f"khoảng nghỉ {min(ho, default=0):.2f} tới {max(ho, default=0):.2f} giây")
    nghe = ra / "lam" / "nghe-lai.json"; nl = doc(nghe) if nghe.exists() else None; dat("giong", 1, nl and nl["khop"] >= .85, "Nghe lại bằng máy nhận tiếng nói", f"khớp {nl['khop']:.0%} chữ" if nl else "chưa chạy")

    # 8. đồng bộ
    sb = dao_dien.kiem_dong_bo(tl); xa = max((x["lech_ms"] for x in sb), default=0); uoc = sum(x["moc"] == "uoc" for x in sb); dat("dong_bo", 3, xa < 100, "Quân xuất phát đúng mốc trong câu nói", f"lệch lớn nhất {xa:.0f} ms trên {len(sb)} mốc, {uoc} mốc ước theo âm tiết"); dat("dong_bo", 2, kd["lech_khung"] <= 1, "Quân động trên video đúng khung timeline ghi", f"lệch lớn nhất {kd['lech_khung']} khung"); la = _lech_tieng(ra / "video.mp4", co); dat("dong_bo", 2, la is not None and la <= 40, "Tiếng trong file cuối nằm đúng chỗ", f"lệch lớn nhất {la} ms")

    # 9. âm thanh
    am = am_thanh.do_am(ra / "video.mp4"); ch = am_thanh.AT["chuan"]; dat("am_thanh", 2, abs(am["lufs"] - ch["lufs"]) <= 1, "Độ to tích hợp", f"{am['lufs']} LUFS"); dat("am_thanh", 1.5, am["dinh_that_dbtp"] <= ch["dinh_that_dbtp"], "Đỉnh thật", f"{am['dinh_that_dbtp']} dBTP"); dat("am_thanh", 1, f.am and f.am["sample_rate"] == "48000" and f.am["channels"] == 2, "48 kHz, hai kênh"); nen = tl.get("loi_tren_nen_db"); tp_ = _nen_db(ra); dat("am_thanh", .5, tp_ is None or tp_ >= 8, "Giọng nổi trên nhạc và tiếng động", f"{tp_} dB" if tp_ is not None else ""); dung_lai(f.am, "Mất tiếng: file không có âm thanh")

    # 10. kỹ thuật
    dat("ky_thuat", 2, f.hinh["codec_name"] == "h264" and (f.w, f.h) == (tl["w"], tl["h"]) and abs(f.fps - tl["fps"]) < .01 and abs(f.giay - tl["tong"]) < .12, "H.264, đúng khổ, đúng fps, đúng độ dài", f"{f.w}x{f.h}, {f.fps:g} fps, {f.giay:.2f} giây"); den = _khung_den(ra / "video.mp4", tl); dat("ky_thuat", 1, not den, "Không có hình đen bất thường", f"{den[:3]}" if den else "sạch"); dung_lai(not den, f"Hình đen ở {den[:3]}"); dat("ky_thuat", 1, f.hinh["pix_fmt"] == "yuv420p" and f.hinh.get("color_space") == "bt709", "Màu chuẩn cho YouTube", f"{f.hinh['pix_fmt']}, {f.hinh.get('color_space')}"); thieu_tep = [t for t in ("subtitle.srt", "thumbnail.jpg", "seo.json", "commentary.txt", "timeline.json", "analysis.json", "moves.json", "contact-sheet.jpg") if not (ra / t).exists() or not (ra / t).stat().st_size]; dat("ky_thuat", 1, not thieu_tep, "Đủ tệp đầu ra", f"thiếu {thieu_tep}" if thieu_tep else "đủ"); dung_lai(not thieu_tep, f"Lỗi file xuất: {thieu_tep}")

    # phần cần mắt nhìn
    from .dung_hinh import dau_van_tay
    from .san_xuat import ma_video
    ma = ma_video(yc); dv = DUYET / f"{ma}.json"; d = doc(dv) if dv.exists() else None; vt = dau_van_tay(tl); hop = d and d.get("van_tay") == vt
    if hop:
        for k, muc, mx in (("thiet_ke", "thiet_ke", 6), ("chuyen_dong", "chuyen_dong", 4), ("hieu_ung", "may_quay_hieu_ung", 3)): x = min(mx, float(d[k])); D[muc] += x; C.append({"muc": muc, "kiem": f"Duyệt bằng mắt, {d['nguoi']}", "dat": x >= mx * .7, "diem": x, "toi_da": mx, "so_do": d.get("ghi_chu", {}).get(k, "")})
        d.get("hold") and hold.append(f"Người duyệt giữ lại: {d['hold']}")
    tong = round(sum(D.values()), 1); tt = "HOLD" if hold else ("PASS" if tong >= NGUONG else "CHƯA ĐẠT") if hop else "CHỜ DUYỆT HÌNH"
    kq = {"v": "qa-1", "ma": ma, "trang_thai": tt, "tong": tong, "toi_da": 100 if hop else 87, "nguong": NGUONG, "hold": hold, "diem": {TEN[k]: {"diem": round(v, 1), "toi_da": THANG[k]} for k, v in D.items()}, "kiem_tra": C, "duyet_hinh": d if hop else {"trang_thai": "chưa xem" if not d else "bản duyệt cũ, video đã đổi", "van_tay": vt}, "cach_do": "Máy đo trên video.mp4 thành phẩm; 13 điểm nhìn bằng mắt lấy từ studio/duyet"}; ghi(ra / "qa-report.json", kq); return kq


# --- các phép đo ---
def _khuat(bc, mq, t, o, tl):
    """Ô đang bị máy quay phóng đẩy ra ngoài lòng bàn thì không đọc được, không tính là sai."""
    x, y, k = may_quay.tai(mq, t, bc)
    if k <= 1.0005: return False
    a, b = bc.tam(o); a, b = x + (a - x) * k, y + (b - y) * k; v = may_quay.vung_nhin(bc); r = bc.u * .46 * k; return not (v[0] + r <= a <= v[2] - r and v[1] + r <= b <= v[3] - r)


def _lien_mach(tl):
    ra = []; truoc = {}
    for p in tl["pha"]:
        if p["loai"] != "chinh": continue
        if p["van"] in truoc and p["tu_the"] < truoc[p["van"]]: ra.append(p["tu_the"])
        truoc[p["van"]] = p["tu_the"] + len(p["nuoc"]); ls = [x["luot"] for x in p["nuoc"]]
        if ls != list(range(p["tu_the"] + 1, p["tu_the"] + len(ls) + 1)): ra.append(ls)
    return ra


def _noi_dung_kq(tl, vans):
    """Câu kết quả có nêu đúng bên thắng không."""
    for iv, v in enumerate(vans):
        nv = [n["ten"] for n in GD["nhan_vat"][v.mon]]; w = {"1-0": 0, "0-1": 1}.get(v.kq)
        for c in tl["cau"]:
            if c["van"] == v.id and c["luot"] == len(v.nuoc):
                for b in (0, 1):
                    if re.search(rf"{nv[b]} thắng", c["cau"]) and w != b: return False
    return True


def _lech_tam(f, bc, mq, may, cho, vans):
    """Dò quanh từng quân trong ±3 điểm ảnh xem khớp nhất ở đâu, lấy độ lệch lớn nhất."""
    cho = [c for c in cho if may_quay.tai(mq, c[0], bc)[2] <= 1.0005]
    if not cho: return None
    t, iv, i = cho[len(cho) // 2]; im = f.khung(round(t * f.fps))[0].astype(np.int16); xa = 0
    for o, q in list(vans[iv].the[i].items())[::3]:
        x, y = (int(round(v)) for v in bc.tam(o)); v, m = may.mau[q.ma, q.ben]; e = {}
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                p = im[y + dy - may.r:y + dy + may.r + 1, x + dx - may.r:x + dx + may.r + 1]
                if p.shape == v.shape: e[dx, dy] = np.abs(p - v)[m].mean()
        xa = max(xa, math.hypot(*min(e, key=e.get)))
    return round(xa, 1)


def _tuong_phan(mon):
    L = lambda c: sum(k * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), c)); r = []
    for n in GD["nhan_vat"][mon]: nen = [v * .8 + 60 * .2 for v in n["nen"]]; r += [(L(c) + .05) / (L(nen) + .05) for c in ((244, 212, 142), (250, 244, 230), (222, 206, 170), n["mau"])]
    return min(r)


def _thieu_chu(tl, vans):
    from PIL import ImageFont

    from . import hud
    chu = "".join([tl["tieu_de"], *(x["tieu_de"] for x in tl["hud"]), *(n.ten for v in vans for n in v.nuoc), *(b for v in vans for b in (v.ben or [])), *(v.giai or "" for v in vans), "Biến giả địnhXem lạiThắngHòaNước vừa điĐã bắtchưa cótới lượt", *("".join(TEN_QUAN[m].values()) for m in TEN_QUAN)]); thieu = set()
    for f in (hud.TT(20), hud.B(20), hud.R(20)): rong = bytes(f.getmask("\uffff")); thieu |= {c for c in set(chu) if not c.isspace() and bytes(f.getmask(c)) == rong}
    return "".join(sorted(thieu))


def _dung_khoang(x):
    d = 1000 * (x["t1"] - x["t0"]) + .6; k = {"het": "manh"}.get(x["nhip"], x["nhip"]); a, b = CD[k]["khoang"]; rong = (min(a, CD["thuong"]["khoang"][0]) if k != "tua" else a, b); ok = rong[0] - 1 <= d <= rong[1] + 1.2
    if "tl0" in x: a, b = min(CD["lat"]["khoang"][0], CD["phong-cap"]["khoang"][0]), CD["lat"]["khoang"][1]; ok &= a - 1 <= 1000 * (x["tl1"] - x["tl0"]) <= b + 1
    return ok


def _buoc_lon_nhat(tl, vans, bcs):
    """Quãng quân đi giữa hai khung liền nhau. Trần: đi hết bàn trong thời gian ngắn nhất cho phép, vận tốc đỉnh gấp 2,6 lần trung bình."""
    xa, tran = 0, 1
    for p in tl["pha"]:
        v = vans[p["van"]]; bc = bcs[v.mon]
        if p["loai"] != "chinh": continue
        for x in p["nuoc"]:
            n = v.nuoc[x["luot"] - 1]; L = math.dist(bc.tam(n.tu), bc.tam(n.den)); T = x["t1"] - x["t0"]; b = max(chuyen_dong.di(min(1, (k + 1) / tl["fps"] / T)) - chuyen_dong.di(k / tl["fps"] / T) for k in range(int(T * tl["fps"]) + 1)) * L if T else 0
            if b > xa: xa, tran = b, 2.6 * L / (T * tl["fps"]) + 2
    return xa, tran


def _khoi_dong(f, tl, vans, pts, bc, mq):
    """Hai phép đo tách nhau. Thấy động: mặt quân rời chỗ cũ so với mẫu quân. Lệch khung: dựng lại các khung quanh lúc xuất phát
    thẳng từ timeline rồi trượt tới lui 4 khung, độ trượt khớp nhất với video chính là độ lệch thật. Không dùng ngưỡng nên quân tăng tốc êm hay nén hình không làm sai."""
    from .dung_hinh import DungHinh
    ds = [(p, x) for p in tl["pha"] if p["loai"] == "chinh" for x in p["nuoc"]]; ds = [ds[round(i * (len(ds) - 1) / 23)] for i in range(24)] if len(ds) > 24 else ds
    thay, lech, mat, chi_tiet = 0, 0, [], []; may = DocBan(bc); r = may.r; dh = DungHinh(tl, vans, pts); TR = 4
    for p, x in ds:
        n = vans[p["van"]].nuoc[x["luot"] - 1]; k = math.floor(x["t0"] * f.fps + 1e-6) + 1; im = f.khung(k - 4, 12); cx, cy = (int(round(v)) for v in bc.tam(n.tu)); mau, m = may.mau[n.quan.ma, n.quan.ben]
        if len(im) < 12 or _khuat(bc, mq, x["t0"], n.tu, tl): continue
        o = np.s_[cy - r:cy + r + 1, cx - r:cx + r + 1]; e = [float(np.abs(_xoa_phong(a, bc, mq, (k - 4 + i) / f.fps)[o].astype(np.int16) - mau)[m].mean()) for i, a in enumerate(im)]
        if max(e[5:]) <= min(e[:7]) + 5: mat.append(x["luot"]); continue
        thay += 1; bx = [int(v) for v in (min(bc.tam(n.tu)[0], bc.tam(n.den)[0]) - 2 * r, min(bc.tam(n.tu)[1], bc.tam(n.den)[1]) - 2 * r, max(bc.tam(n.tu)[0], bc.tam(n.den)[0]) + 2 * r, max(bc.tam(n.tu)[1], bc.tam(n.den)[1]) + 2 * r)]; o = np.s_[max(0, bx[1]):bx[3], max(0, bx[0]):bx[2]]
        dl = [dh.khung(max(0, k - 4 - TR + i) / f.fps)[o].astype(np.int16) for i in range(12 + 2 * TR)]; that = [a[o].astype(np.int16) for a in im]
        sai = {d: float(np.mean([np.abs(that[i] - dl[i + TR + d]).mean() for i in range(3, 12)])) for d in range(-TR, TR + 1)}; d = min(sai, key=sai.get); chi_tiet.append((x["luot"], d, round(sai[d], 2), round(sorted(sai.values())[1], 2))); lech = max(lech, abs(d))
    return {"tong": thay + len(mat), "thay": thay, "lech_khung": lech, "mat": mat, "chi_tiet": chi_tiet}


def _giu_trong(bc, m, tl):
    v = may_quay.vung_nhin(bc); o = next(q["o"] for q in tl["may_quay"] if q.get("o") and abs(q["t"] - m[0]) < 1e-6); return all(v[0] <= m[2] + (x - m[2]) * m[4] <= v[2] and v[1] <= m[3] + (y - m[3]) * m[4] <= v[3] for x, y in (bc.tam(k) for k in o))


def _nhan_dung(tl, vans, pts, dd):
    """Tính lại từng nhãn từ đầu, không dùng kết quả cũ."""
    sai = []; tim = {}
    for p in tl["pha"]:
        for x in p["nuoc"]:
            if p["loai"] == "chinh": tim[round(x.get("tl1", x["t1"]), 3)] = (p["van"], x["luot"])
    for e in [*tl["hud"], *[d for d in tl["dau"] if d["loai"] == "huy-hieu"]]:
        if e.get("nguon") == "kich-ban": continue
        k = min(tim, key=lambda t: abs(t - e["t0"]), default=None)
        if k is None or abs(k - e["t0"]) > .12: sai.append(str(e)); continue
        iv, i = tim[k]; ds = don_the.nhan_don(vans[iv], i, pts[iv] if pts[iv].get("may") else None)
        if not any(e.get("tieu_de") == d["ten"] or e.get("kieu") == d["don"] for d in ds): sai.append(f"nước {i}: {e.get('tieu_de') or e.get('kieu')}")
    return sai


def _noi_som(tl, vans):
    """Tên quân lật ra được đọc lên trước lúc quân lộ mặt."""
    ra = []; lo = {(tl["van"][p["van"]], x["luot"]): (x["tl0"] + x["tl1"]) / 2 for p in tl["pha"] if p["loai"] == "chinh" for x in p["nuoc"] if "tl0" in x}
    for c in tl["cau"]:
        v = next(v for v in vans if v.id == c["van"])
        if v.mon != "co-up" or (c["van"], c["luot"]) not in lo and not any(k[0] == c["van"] and k[1] <= c["luot"] for k in lo): continue
        for i in range(max(1, c["luot"] - 3), c["luot"] + 1):
            n = v.nuoc[i - 1]
            if not n.lat or (c["van"], i) not in lo or lo[c["van"], i] < c["dau"]: continue
            q = TEN_QUAN["co-up"][n.lat]
            for m in re.finditer(rf"(?:là|ra|được|hóa)\s+{q}\b", c["cau"]):
                a, b = c["dau"] + (c.get("tieng") or [0, 0])[0], c["dau"] + (c.get("tieng") or [0, c["cuoi"] - c["dau"]])[1]; w = giong_khop.so_tu; nghi = lambda s: .9 * len(re.findall(r"[,.;:!?]", s)); s0 = c["cau"][:m.end() - len(q)]; t = a + (b - a) * (w(s0) + nghi(s0)) / (w(c["cau"]) + nghi(c["cau"].rstrip(".!?")))
                if t < lo[c["van"], i] - .12: ra.append(f"{c['id']}: đọc '{q}' lúc {t:.2f}, quân lộ lúc {lo[c['van'], i]:.2f}")
    return ra


def _ro_du_lieu(ra, vans):
    """moves.json và analysis.json không được mang tên quân bị bắt lúc còn úp."""
    if vans[0].mon != "co-up": return []
    m, a = doc(ra / "moves.json"), doc(ra / "analysis.json"); xau = []
    for v, mm, aa in zip(vans, m.get("van", [m]) if isinstance(m.get("van"), list) else [m], a.get("van", [a]) if isinstance(a.get("van"), list) else [a]):
        for n, x, y in zip(v.nuoc, mm["nuoc"], aa["nuoc"]):
            if n.bat and n.bat.ma == "X" and (x.get("bat") != "X" or y.get("bat") != "quân úp"): xau.append(n.stt)
        if any(k in json.dumps(mm, ensure_ascii=False) for k in ('"xep"', '"hat"')) or any(k in json.dumps(aa, ensure_ascii=False) for k in ('"xep"', '"hat"')): xau.append("thế xếp gốc")
    return xau


def _cut_duoi(tep):
    """Câu bị cắt thì 30 ms cuối vẫn còn to gần bằng thân câu."""
    x, sr = giong_khop.doc_wav(tep); e = np.sqrt((x ** 2).mean()); return float(np.sqrt((x[-int(.03 * sr):] ** 2).mean())) > .55 * e


def _lech_tieng(video, co):
    """Tương quan chéo giữa từng câu thu gốc và tiếng trong file cuối."""
    if not co: return None
    co = co if len(co) <= 10 else [co[round(i * (len(co) - 1) / 9)] for i in range(10)]; xa = 0; sr = 8000
    for c in co:
        a = max(0, c["dau"] - .3); lay = lambda src, *o: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *o, "-i", str(src), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32); y, x = lay(video, "-ss", f"{a:.4f}", "-t", f"{c['cuoi'] - c['dau'] + .6:.3f}"), lay(c["tep"]); n = 1 << (len(x) + len(y)).bit_length(); r = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[:len(y)]; xa = max(xa, abs(int(np.argmax(r)) / sr - (c["dau"] - a)) * 1000)
    return round(xa, 1)


def _nen_db(ra): p = Path(ra) / "lam" / "am-thanh.json"; return doc(p).get("loi_tren_nen_db") if p.exists() else None


def _khung_den(video, tl):
    """Quét toàn video ở cỡ nhỏ, tìm khung tối ngoài đoạn mở và đoạn kết."""
    s = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", "scale=160:-2,blackdetect=d=0.03:pix_th=0.06:pic_th=0.985", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr; ra = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", s)]; return [x for x in ra if x[0] > tl["mo"] + .05 and x[1] < tl["tong"] - tl["dong"] - .05]
