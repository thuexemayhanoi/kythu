"""Thư viện tài sản (Asset Library) và Master Matrix. Tài sản nào cũng được vẽ hoặc phát thử rồi mới ghi vào sổ; điểm QA là số phép thử đạt trên tổng số."""
import csv
import hashlib
from pathlib import Path

import numpy as np

from . import GOC, PHIEN_BAN, am_thanh, ban_ve, cau_hinh, chien_thuat, doc, hieu_ung, quan_ve, ve

BANG = GOC / "studio" / "master-matrix"; GOC_KENH = "Kênh tự làm bằng mã trong kho"
COT = ["ma", "ten", "nhom", "duong_dan", "phien_ban", "kich_thuoc", "nguon", "giay_phep", "trang_thai", "diem_qa", "phep_thu", "noi_su_dung"]


def _diem(thu): d = sum(bool(v) for v in thu.values()); return round(100 * d / len(thu)), "; ".join(f"{k}: {'đạt' if v else 'HỎNG'}" for k, v in thu.items())


def liet_ke():
    ra = []; them = lambda ma, ten, nhom, dd, kt, thu, dung, nguon=GOC_KENH, gp="Thuộc kênh": ra.append(dict(zip(COT, [ma, ten, nhom, dd, PHIEN_BAN, kt, nguon, gp, "", *_diem(thu), dung]))); mau_nen = {}
    ten_mon = {"co-vua": "cờ vua", "co-tuong": "cờ tướng", "co-up": "cờ úp"}; KHO = ban_ve.KHO
    for mon in ten_mon:
        for kho in ("ngang", "doc", "doc-day"):
            bc = ban_ve.BoCuc(mon, kho); im = ban_ve.nen_ban(bc); mau_nen[mon, kho] = im; b = im[bc.y:bc.y + bc.bh, bc.x:bc.x + bc.bw]; them(f"BAN-{mon}-{kho}", f"Bàn {ten_mon[mon]}, khổ {kho}", "Bàn cờ", "ban-co/ban.py, studio/ban_ve.py", f"{bc.bw}x{bc.bh}", {"đúng khổ": im.shape[:2] == (bc.h, bc.w), "có nội dung": b.std() > 8, "nằm trọn trong hình": bc.x >= 22 and bc.y >= 22 and bc.x + bc.bw + 22 <= bc.w and bc.y + bc.bh + 22 <= bc.h}, f"studio, khổ {kho}")
        for kho in ("ngang", "doc"): f = GOC / f"ban-co/nen/{mon}_{kho}.png"; from PIL import Image; k = Image.open(f); them(f"NEN-{mon}-{kho}", f"Phông trăng núi {ten_mon[mon]}, {kho}", "Nền", str(f.relative_to(GOC)), f"{k.width}x{k.height}", {"mở được": True, "đủ nét": min(k.size) >= 900}, f"bàn {ten_mon[mon]}")
    quan = [("co-vua", m, b) for m in "KQRBNP" for b in (0, 1)] + [("co-tuong", m, b) for m in "KABNRCP" for b in (0, 1)] + [("co-up", "X", b) for b in (0, 1)]; from .hud import TEN_QUAN
    dau_van = {(mon, m, b): hashlib.md5(quan_ve.mat(mon, m, b, 980).tobytes()).hexdigest() for mon, m, b in quan}
    for mon, m, b in quan:
        a = quan_ve.mat(mon, m, b, 980); them(f"QUAN-{mon}-{m}{'d' if b else 't'}", f"{TEN_QUAN[mon][m].capitalize()} {['trắng', 'đen'][b] if mon == 'co-vua' else ['đỏ', 'đen'][b]}", "Quân úp" if m == "X" else "Quân cờ", "ban-co/quan.py" if mon == "co-vua" else "ban-co/ban.py: disc()", f"{a.shape[1]}x{a.shape[0]}, vẽ gấp đôi", {"có hình": a[..., 3].max() == 255, "mép khử răng cưa ở cỡ vẽ thật": _mep(mon, m, b), "không trùng mẫu khác": list(dau_van.values()).count(dau_van[mon, m, b]) == 1}, "bàn, bảng Đã bắt, ảnh bìa")
    for mon in ten_mon: them(f"KHUNG-{mon}", f"Bảng thông tin hai bên, {ten_mon[mon]}", "Khung", "studio/hud.py", "432x1024 và 884x88", {"có cấu hình nhân vật": len(cau_hinh('giao-dien')['nhan_vat'][mon]) == 2}, "mọi video")
    for f, ten in (("Charm-Bold", "Charm"), ("BeVietnamPro-SemiBold", "Be Vietnam Pro nửa đậm"), ("BeVietnamPro-Medium", "Be Vietnam Pro vừa")):
        from PIL import ImageFont
        k = ImageFont.truetype(str(GOC / f"ban-co/font/{f}.ttf"), 40); rong = bytes(k.getmask("\uffff")); them(f"CHU-{f}", ten, "Font chữ", f"ban-co/font/{f}.ttf", f"{(GOC / f'ban-co/font/{f}.ttf').stat().st_size // 1024} KB", {"đủ chữ Việt": all(bytes(k.getmask(c)) != rong for c in "ăâđêôơưẮẰẲẴẶấầẩẫậếềểễệốồổỗộớờởỡợứừửữựỳỵỷỹ")}, "bảng tên, tiêu đề, ảnh bìa", "Google Fonts", "SIL OFL 1.1")
    them("CHU-NotoSerifCJK", "Noto Serif CJK đậm", "Font chữ", "gói hệ thống fonts-noto-cjk", "hệ thống", {"đủ chữ Hán trên quân": Path("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc").exists()}, "mặt quân cờ tướng, chữ trên sông", "Google, Adobe", "SIL OFL 1.1")
    bc = ban_ve.BoCuc("co-vua", "ngang"); nen = mau_nen["co-vua", "ngang"]
    def ve_dau(d): im = nen.copy(); [chien_thuat.ve_dau(im, bc, {"t0": 0, "t1": 2, **d}, 1, l) for l in ("duoi", "tren")]; x = np.abs(im.astype(int) - nen).max(-1); sau = nen.copy(); [chien_thuat.ve_dau(sau, bc, {"t0": 0, "t1": 2, **d}, 2.5, l) for l in ("duoi", "tren")]; return {"thấy trên bàn": (x > 20).sum() > 200, "tắt hẳn khi hết giờ": np.array_equal(sau, nen)}
    D = {"tan-cong": ("Mũi tên tấn công", {"loai": "mui-ten", "tu": (1, 1), "den": (5, 5)}, "Mũi tên"), "phong-thu": ("Mũi tên phòng thủ", {"loai": "mui-ten", "tu": (1, 1), "den": (5, 5)}, "Mũi tên"), "bien": ("Mũi tên biến giả định", {"loai": "mui-ten", "tu": (1, 1), "den": (5, 5)}, "Mũi tên"), "de-doa": ("Đường đe dọa", {"loai": "duong", "o": [(1, 1), (1, 6)]}, "Mũi tên"), "chieu": ("Đường chiếu", {"loai": "duong", "o": [(1, 1), (1, 6)]}, "Mũi tên"), "muc-tieu": ("Vòng mục tiêu", {"loai": "vong", "o": [(3, 3)]}, "Highlight"), "khong-giu": ("Vòng quân không được bảo vệ", {"loai": "vong", "o": [(3, 3)]}, "Highlight"), "nguy": ("Vùng nguy hiểm", {"loai": "nguy", "o": [(3, 3)]}, "Highlight"), "ghim": ("Quân bị ghim", {"loai": "ghim", "o": [(0, 0), (3, 3), (6, 6)]}, "Highlight"), "phoi-hop": ("Số thứ tự đòn phối hợp", {"loai": "so", "o": [(2, 2), (4, 4)]}, "Highlight"), "xuat-sac": ("Huy hiệu nước xuất sắc", {"loai": "huy-hieu", "o": (3, 3)}, "Biểu tượng"), "sai-lam": ("Huy hiệu sai lầm", {"loai": "huy-hieu", "o": (3, 3)}, "Biểu tượng")}
    for k, (ten, d, nhom) in D.items(): them(f"DAU-{k}", ten, nhom, "studio/chien_thuat.py", "vector", ve_dau({"kieu": k, **d}), "dao_dien tự gắn khi luật xác nhận, hoặc chỉ dẫn trong kịch bản")
    for mon, t in (("co-vua", "Tô ô đi và ô đến"), ("co-tuong", "Vệt đứt và quầng vàng nước vừa đi")): b = ban_ve.BoCuc(mon, "ngang"); im = mau_nen[mon, "ngang"].copy(); chien_thuat.nuoc_vua_di(im, b, (1, 1), (4, 4), 1, 0); them(f"DAU-nuoc-vua-di-{mon}", t, "Highlight", "studio/chien_thuat.py", "vector", {"thấy trên bàn": (np.abs(im.astype(int) - mau_nen[mon, "ngang"]).max(-1) > 20).sum() > 200}, "mọi nước đi")
    for k, ten in hieu_ung.TEN.items():
        e = {"ten": k, "o": (3, 3), "tu": (1, 1), "den": (5, 5), "t0": 0, "t1": 1, "hat": 1}; im = nen.copy(); [hieu_ung.ve_hieu_ung(im, bc, e, .45, l) for l in ("duoi", "tren")]; sau = nen.copy(); [hieu_ung.ve_hieu_ung(sau, bc, e, 1.01, l) for l in ("duoi", "tren")]; lai = nen.copy(); [hieu_ung.ve_hieu_ung(lai, bc, e, .45, l) for l in ("duoi", "tren")]; them(f"HU-{k}", ten, "Hiệu ứng", "studio/hieu_ung.py", "công thức", {"thấy được": (np.abs(im.astype(int) - nen).max(-1) > 12).sum() > 150, "tắt hẳn khi hết giờ": np.array_equal(sau, nen), "vẽ lại y hệt": np.array_equal(im, lai)}, "dao_dien, theo loại nước")
    cc = _thu_chuyen_canh()
    for k, ten in (("chuyen-the", "Hòa hai thế cờ"), ("bien", "Vào ra biến giả định, viền nét đứt"), ("xem-lai", "Vào ra đoạn xem lại"), ("mo-dong", "Mở sáng và đóng tối")): them(f"CC-{k}", ten, "Chuyển cảnh", "studio/dung_hinh.py", "0,25 tới 0,55 giây", cc[k], "đổi pha, đầu và cuối video")
    for k, ten in am_thanh.TEN.items(): x = am_thanh.tieng(k); them(f"AM-{k}", ten, "Âm thanh", "studio/am_thanh.py", f"{x.shape[1] / 48000:.1f} giây, 48 kHz, 2 kênh", {"có tiếng": np.abs(x).max() > .9, "không lệch nền": abs(float(x.mean())) < .02, "tắt êm": np.abs(x[:, -200:]).max() < .05}, "dao_dien, đặt đúng lúc quân chạm")
    for m, ten in ((1, "thong thả"), (2, "dồn dập"), (3, "cao trào")): x = am_thanh.nhac(17, m); them(f"NHAC-{m}", f"Nhạc ngũ cung mức {m}, {ten}", "Âm thanh", "studio/am_thanh.py: nhac()", f"vòng {x.shape[1] / 48000:.1f} giây", {"có tiếng": np.abs(x).max() > .5, "nối vòng êm": abs(float(x[0, 0] - x[0, -1])) < .12}, "nền của mọi video, đổi mức theo lời")
    for k, c in cau_hinh("may-quay")["mau"].items(): them(f"MQ-{k}", f"Máy quay {k}", "Camera preset", "studio/cau-hinh/may-quay.json", f"tỉ lệ {c['ti_le']}, {c['giay']} giây", {"không quá trần": c["ti_le"] <= max(cau_hinh('may-quay')['toi_da'].values())}, "dao_dien")
    for k, c in cau_hinh("chuyen-dong").items():
        if isinstance(c, dict): them(f"CD-{k}", f"Nhịp {k}", "Motion preset", "studio/cau-hinh/chuyen-dong.json", f"{c['dung']} mili giây", {"trong khoảng cho phép": c["khoang"][0] <= c["dung"] <= c["khoang"][1]}, "dao_dien, chuyen_dong")
    for k, ten in (("ngang", "Ảnh bìa ngang 1280x720"), ("doc", "Ảnh bìa dọc 1080x1920")): them(f"BIA-{k}", ten, "Thumbnail template", "studio/anh_bia.py", ten.split()[-1], cc["bia-" + k], "thumbnail.jpg")
    for k, ten in (("mo", "Thẻ mở"), ("ket", "Thẻ kết")): them(f"THE-{k}", f"{ten} cho video dài trên 7 phút", "Intro và outro", "studio/dung_hinh.py: _the()", "theo khổ hình", cc["the-" + k], "video dài")
    for a in ra: a["trang_thai"] = "PUBLISHED" if a["diem_qa"] == 100 else "BLOCKED"
    return ra


def _mep(mon, ma, ben):
    """Vẽ quân lên nền phẳng đúng cỡ trong video, đếm điểm ảnh pha giữa màu nền và màu viền quân."""
    bc = ban_ve.BoCuc(mon, "ngang"); im = np.full((160, 160, 3), (0, 255, 0), np.uint8); quan_ve.ve_quan(im, bc, type("Q", (), {"ma": ma, "ben": ben}), 80, 76); tren = im[:76].astype(int); g = tren[..., 1] - tren[..., [0, 2]].max(-1); return int(((g > 30) & (g < 225)).sum()) >= 40


def _thu_chuyen_canh():
    """Dựng khung thật ở giữa và hai bên từng chỗ chuyển cảnh, từng thẻ, từng mẫu ảnh bìa, rồi so điểm ảnh."""
    import tempfile

    from . import anh_bia, dung_hinh, san_xuat
    from .van import Van, tim
    v = Van(*tim("TH02")); k = san_xuat.KHO["ngang"]; pha = [{"t0": 0, "loai": "chinh", "van": 0, "tu_the": 30, "nuoc": []}, {"t0": 2, "loai": "bien", "van": 0, "tu_the": 30, "bien": ["e2c2"], "nuoc": [{"luot": 31, "t0": 2.6, "t1": 3.0, "nhip": "thuong"}]}, {"t0": 4, "loai": "xem-lai", "van": 0, "tu_the": 28, "nuoc": [{"luot": 29, "t0": 4.6, "t1": 5.2, "nhip": "xem-lai"}]}, {"t0": 6, "loai": "chinh", "van": 0, "tu_the": 40, "nuoc": []}]
    tl = {"kho": "ngang", "w": k["w"], "h": k["h"], "fps": 30, "mo": .4, "dong": .4, "tong": 12, "khung": 360, "tieu_de": "Thử", "phong_cach": "kiem-hiep", "van": [v.id], "cau": [], "dau": [], "hieu_ung": [], "may_quay": [], "tieng": [], "hud": [], "pha": pha, "the": [{"t0": 7, "t1": 8.5, "dong": ["Thẻ mở", "thử", "thử"]}, {"t0": 9, "t1": 10.5, "dong": ["Thẻ kết", "thử", "thử"]}]}; d = dung_hinh.DungHinh(tl, [v], [{"nuoc": [{} for _ in v.nuoc]}]); K = lambda t: d.khung(t).astype(np.int16); khac = lambda a, b: (np.abs(K(a) - K(b)).max(-1) > 14).mean(); r = {}
    r["chuyen-the"] = {"giữa chừng khác cả hai đầu": khac(6.12, 5.9) > .002 and khac(6.12, 6.8) > .002, "xong thì đứng yên": khac(6.8, 6.9) < .02}
    r["bien"] = {"bàn đổi màu rõ": khac(1.8, 3.6) > .1, "trở về thì hết màu biến": np.abs(K(6.9)[80:1000, 520:1400].mean((0, 1)) - K(1.8)[80:1000, 520:1400].mean((0, 1))).max() < 6}
    r["xem-lai"] = {"có viền xem lại": khac(5.6, 6.9) > .005}
    r["mo-dong"] = {"mở từ tối": K(0).mean() < 4, "đóng về tối": K(12).mean() < 4, "sáng dần": K(0).mean() < K(.2).mean() < K(.6).mean()}
    for t, ten in ((7.7, "mo"), (9.7, "ket")): r["the-" + ten] = {"thấy thẻ": khac(t, 8.8) > .01, "tắt hẳn": khac(8.8, 11) < .03}
    for kho, co in (("ngang", (1280, 720)), ("doc", (1080, 1920))): im = np.asarray(anh_bia.ve_bia(v, 34, [], "Bỏ Mã | Dâng Pháo", "thử", tempfile.mktemp(suffix=".jpg"), kho == "ngang")); trong = np.asarray(anh_bia.ve_bia(v, 34, [], " | ", " ", tempfile.mktemp(suffix=".jpg"), kho == "ngang")); r["bia-" + kho] = {"đúng khổ": im.shape[1::-1] == co, "thấy chữ": (np.abs(im.astype(int) - trong).max(-1) > 60).mean() > .02}
    return r


HANG_MUC = [("Board Renderer", "ban_ve.py", "Vẽ bàn theo bố cục, 3 môn, 3 khổ"), ("Piece Renderer", "quan_ve.py", "28 mẫu quân, mặt và bóng tách rời"), ("Game State Manager", "van.py", "Theo dõi từng quân bằng mã số"), ("Rules Validator", "van.py, dau_truong/", "Đối chiếu trọng tài sau từng nước"), ("Engine Analysis", "phan_tich.py", "3 mức, cache JSON, ghi engine và độ sâu"), ("Move Animation", "chuyen_dong.py", "Đi, nhảy, ăn, lật, nhập thành, phong cấp"), ("Camera Director", "may_quay.py", "Phóng trong lòng bàn, giữ ô quan trọng"), ("Tactical Visualization", "chien_thuat.py, don_the.py", "Nhận đòn bằng luật, vẽ dưới quân"), ("Visual Effects", "hieu_ung.py", "9 hiệu ứng công thức"), ("Audio Engine", "am_thanh.py", "18 tiếng, nhạc 3 mức, tự hạ khi có lời"), ("Commentary Engine", "loi_binh.py, tu_soan.py", "Kịch bản tay hoặc máy viết, có chấm"), ("Voice Synchronization", "giong_khop.py, nghe_lai.py", "Mốc trong câu theo quãng nghỉ thật"), ("Timeline Director", "dao_dien.py", "Giọng là gốc thời gian"), ("Video Renderer", "dung_hinh.py", "Chia mảnh, nối lại, không ghi ảnh tạm"), ("Thumbnail Generator", "anh_bia.py", "Ngang và dọc"), ("SEO Generator", "seo.py", "Tiêu đề, mô tả, thẻ, hồi, bình luận ghim"), ("Automatic QA", "kiem.py", "Thang 100, HOLD, đọc ngược bàn từ video"), ("Batch Production", "loat.py", "Cổng QA, chia mảnh, thử lại, khử trùng"), ("Asset Library", "tai_san.py", "Thử từng tài sản rồi mới ghi sổ"), ("Production Dashboard", "bang.py", "Một trang HTML")]


def ghi_matrix(ra=None):
    """Ghi tai-san.csv, hang-muc.csv và MASTER-MATRIX.xlsx."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    ds = liet_ke(); BANG.mkdir(parents=True, exist_ok=True); test = doc(GOC / "bao-cao/test-studio.json") if (GOC / "bao-cao/test-studio.json").exists() else {}; loi = set(test.get("hong", [])); video = _video(ra)
    hm = [{"stt": i + 1, "hang_muc": t, "tep": f"studio/{f}", "chuc_nang": m, "co_ma": all((GOC / "studio" / x.strip()).exists() or (GOC / x.strip()).exists() for x in f.split(",")), "so_test": test.get("theo_module", {}).get(f.split(".")[0].split(",")[0], ""), "trang_thai": "QA_PASS" if test and not loi else "IN_PROGRESS"} for i, (t, f, m) in enumerate(HANG_MUC)]; wb = Workbook(); wb.remove(wb.active)
    for ten, bang, rong in (("Hạng mục", hm, [6, 26, 34, 46, 10, 10, 14]), ("Tài sản", ds, [30, 34, 16, 36, 10, 24, 26, 16, 13, 9, 46, 40]), ("Video mẫu", video, [44, 12, 12, 10, 9, 9, 18, 40])):
        if not bang: continue
        with open(BANG / {"Hạng mục": "hang-muc.csv", "Tài sản": "tai-san.csv", "Video mẫu": "video-mau.csv"}[ten], "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, bang[0].keys()); w.writeheader(); w.writerows(bang)
        ws = wb.create_sheet(ten); ws.append([k.replace("_", " ").capitalize() for k in bang[0]]); [ws.append(["có" if v is True else "không" if v is False else v for v in r.values()]) for r in bang]; ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
        for c in ws[1]: c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2E5E54")
        for r in ws.iter_rows(min_row=2):
            for c in r: c.font = Font(name="Arial", size=10); c.alignment = Alignment(vertical="top", wrap_text=True)
        for i, w in enumerate(rong): ws.column_dimensions[get_column_letter(i + 1)].width = w
    wb.save(BANG / "MASTER-MATRIX.xlsx"); nhom = {}
    for a in ds: nhom[a["nhom"]] = nhom.get(a["nhom"], 0) + 1
    return {"tai_san": len(ds), "dat": sum(a["diem_qa"] == 100 for a in ds), "hong": [a["ma"] for a in ds if a["diem_qa"] < 100], "theo_nhom": nhom, "module": len(hm), "video": len(video)}


def _video(ra):
    """Sáu video nghiệm thu là những mã có phiếu duyệt trong studio/duyet. Đọc số từ manifest và qa-report, ghi lại để báo cáo và bảng theo dõi dùng khi không có video trên máy."""
    from . import ghi
    from .kiem import DUYET
    v = []; k = GOC / "bao-cao/video-mau.json"
    for d in sorted(DUYET.glob("*.json")):
        f = Path(ra or GOC / "ra") / d.stem / "manifest.json"
        if not f.exists(): continue
        m = doc(f); q = doc(f.with_name("qa-report.json")); g = m["hieu_suat"]["giay_moi_cong_doan"]; v.append({"ma": m["ma"], "mon": m["mon"], "kho": m["kho"], "giay": m["giay"], "fps": m["fps"], "diem": m["diem"], "trang_thai": m["trang_thai"], "hold": "; ".join(m["hold"]), "theo_muc": {a: f"{b['diem']:g}/{b['toi_da']}" for a, b in q["diem"].items()}, "mat_diem": [f"{c['kiem']}: {c['diem']:g}/{c['toi_da']:g}" + (f", {c['so_do']}" if c["so_do"] else "") for c in q["kiem_tra"] if c["diem"] < c["toi_da"]], "giay_dung_hinh": g.get("dựng hình"), "tong_giay": m["hieu_suat"]["tong_giay"], "mb": round(m["tep"]["video.mp4"]["byte"] / 1e6, 1), "lufs": m["am_thanh"].get("lufs"), "dinh_dbtp": m["am_thanh"].get("dinh_that_dbtp"), "van_tay": m["van_tay"]})
    if v: ghi(k, v)
    return [{a: b for a, b in x.items() if a in ("ma", "mon", "kho", "giay", "fps", "diem", "trang_thai", "hold")} for x in (v or (doc(k) if k.exists() else []))]
