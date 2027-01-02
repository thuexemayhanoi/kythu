"""SEO cho YouTube (SEO Generator). Chỉ dùng dữ kiện của chính ván cờ. Không nhắc tên giọng đọc, tên tệp, số liệu nội bộ."""
import re
from pathlib import Path

import nhac_may

from . import cau_hinh
from .don_the import TEN
from .hud import GD
from .van import MON

TU_KHOA = {"co-vua": ["cờ vua", "bình luận cờ vua", "ván cờ vua hay", "học cờ vua", "chiến thuật cờ vua", "chess tiếng Việt"], "co-tuong": ["cờ tướng", "bình luận cờ tướng", "cờ tướng hay", "ván cờ tướng đỉnh cao", "chiến thuật cờ tướng", "cờ tướng Việt Nam"], "co-up": ["cờ úp", "bình luận cờ úp", "cờ úp hay", "luật cờ úp", "chiến thuật cờ úp", "jieqi"]}
KENH = cau_hinh("kenh"); QUAN = {"Xe", "Pháo", "Mã", "Tốt", "Sĩ", "Tượng", "Tướng", "Hậu", "Vua"}          # tên quân luôn viết hoa
BO = {"video.mp4": ("subtitle.srt", "thumbnail.jpg", "seo.json", 0), "ban-dang.mp4": ("ban-dang.srt", "thumbnail.jpg", "ban-dang-seo.json", 10)}          # bộ SEO đi kèm từng bản video, và số giây phụ đề phải lùi
CAN = ("tieu_de", "mo_ta", "tu_khoa", "hashtag", "ngon_ngu", "danh_muc", "danh_muc_id", "danh_sach_phat", "danh_cho_tre_em", "nhan_ai", "thoi_luong_giay", "kho", "tep")
the = lambda s: "#" + re.sub(r"[^\wÀ-ỹ]", "", s.title())


def _g(s): s = int(s); return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _bia(dau, tl): return " ".join(dau.get("bia", tl["tieu_de"]).replace("|", " ").split())


def viet(vans, tl, dau, dons, kieu):
    v = vans[0]; mon = MON[v.mon]; nguoi = f"{v.ben[0]} – {v.ben[1]}" if v.ben else ""; ngan = tl["tong"] <= 180 and tl["h"] > tl["w"]; ten_don = list(dict.fromkeys(TEN[d] for d in dons if d in TEN and d not in ("chieu", "sai-lam", "xuat-sac", "sat-cuc", "thi-quan")))[:4]
    moc = f"{tl['cau'][0]['cau']} " if len(tl["cau"][0]["cau"]) <= 90 else ""          # hai dòng đầu mô tả hiện ngay dưới video và trong kết quả tìm kiếm: cho câu móc đứng trước
    td = dau.get("seo_tieu_de") or f"{tl['tieu_de']}: {mon.lower()} {nguoi or 'kịch chiến'}"; td = td if len(td) <= 92 else td.rsplit(" | ", 1)[0]; td = td if len(td) <= 92 else td[:92].rsplit(" ", 1)[0]; dau_ = (v.v.get("goc") or {}).get("dau", 0) if v.mon == "co-up" else 0; kq = {("1-0", 0): "Bên đi trước thắng", ("0-1", 1): "Bên đi trước thắng", ("0-1", 0): "Bên đi sau thắng", ("1-0", 1): "Bên đi sau thắng"}.get((v.kq, dau_), "Hai bên hòa" if v.kq == "1/2-1/2" else "Ván chưa ngã ngũ"); ben = GD["nhan_vat"][v.mon]
    mo = [f"{moc}{tl['tieu_de']}: một ván {mon.lower()} kể theo giọng kiếm hiệp.", ""]
    if dau.get("dang") == "bay": mo = [f"{moc}{tl['tieu_de']}: một biến {mon.lower()} kể theo giọng kiếm hiệp.", "", "Đây là biến lý thuyết để học, không phải ván đấu thật."]
    elif dau.get("dang") == "the": mo = [f"{moc}{tl['tieu_de']}: một thế {mon.lower()} kể theo giọng kiếm hiệp.", "", *([f"{v.giai}. Kỳ phổ dừng ở thế này, các nước sau do máy tính tìm ra."] if (v.giai or "").startswith("Thế cuối ván") else ["Đây là thế minh họa, không phải ván đấu thật."])]
    elif v.ben: mo += [f"Kỳ thủ: {ben[0]['phe'].lower()} {v.ben[0]}, {ben[1]['phe'].lower()} {v.ben[1]}."]
    elif v.may: mo += ["Đây là ván máy đấu máy. Máy chỉ thấy những quân đã lật, giống như người chơi thật."]
    if dau.get("dang") not in ("bay", "the"):
        if v.giai: mo += [f"Trận đấu: {v.giai}."]
        mo += [f"Kết quả: {kq.lower()} sau {(len(v.nuoc) + 1) // 2} hiệp."]
    if ten_don: mo += [f"Đòn xuất hiện trong ván: {', '.join(t if t.split()[0] in QUAN else t[0].lower() + t[1:] for t in ten_don)}."]
    ch = chuong(tl) if tl["tong"] >= 180 else []
    if ch: mo += ["", "Các hồi:"] + [f"{_g(t)} {s}" for t, s in ch]
    if v.mon == "co-up": mo += ["", "Luật cờ úp: hai Tướng ngửa, 30 quân còn lại úp và xáo. Quân úp đi theo ô nó đứng, đi xong mới lật ra quân thật."]
    if dau.get("mot_nguon"): mo += ["", "Kỳ phổ ván này theo một nguồn."]
    mo += ["", ("Nước đi được kiểm bằng luật cờ và engine. " if dau.get("dang") in ("bay", "the") else "Nước đi giữ đúng kỳ phổ. ") + "Tên chiêu và nhân vật là hư cấu của kênh. Giọng đọc và hình do máy tính tạo ra.", "", "Bật phụ đề (CC) nếu bạn xem không có tiếng.", "", f"{KENH['ten']}: cờ tướng, cờ úp, cờ vua kể theo giọng kiếm hiệp. {KENH['link']}"]
    the_ = list(dict.fromkeys([the(mon), KENH["the"], "#BinhLuanCo", *([the(v.ben[1] if v.kq == "0-1" else v.ben[0])] if v.ben else []), *(["#Shorts"] if ngan else [])]))
    return {"tieu_de": td, "tieu_de_phu": [f"{tl['tieu_de']} | {mon} {nguoi}".strip()[:95], f"{_bia(dau, tl)} | Bình luận {mon.lower()}"[:95]], "mo_ta": "\n".join(mo + ["", " ".join(the_)]), "tu_khoa": list(dict.fromkeys([*([dau["tu_khoa"]] if dau.get("tu_khoa") else []), *TU_KHOA[v.mon], *(v.ben or []), *[f"{mon.lower()} {t.lower()}" for t in ten_don], tl["tieu_de"].lower(), "cờ kiếm hiệp", KENH["ten"].lower()]))[:25], "hashtag": the_, "chuong": [{"t": _g(t), "ten": s} for t, s in ch],
            "thumbnail": {"chu_lon": _bia(dau, tl), "chu_nho": dau.get("bia_phu", "").strip("-")}, "binh_luan_ghim": f"{tl['cau'][-1]['cau']} Để lại nước bạn chọn ở dưới, video sau mình bình ván được nhiều người gọi tên nhất.",
            "bai_cong_dong": f"{tl['cau'][0]['cau']} Ván này có một nước đổi cả cục diện ở hiệp {(int(dau.get('bia_luot', tl['cau'][len(tl['cau']) // 2]['luot'])) + 1) // 2}. Theo bạn đó là nước cao tay hay liều mạng?", "ngon_ngu": "vi", "danh_muc": "Trò chơi", "danh_muc_id": "20", "danh_sach_phat": dau.get("nhom") or f"{mon} kiếm hiệp", "thoi_luong_giay": round(tl["tong"], 1), "kho": f"{tl['w']}x{tl['h']}", "tep": {"video": "video.mp4", "phu_de": "subtitle.srt", "anh_bia": "thumbnail.jpg"}, "danh_cho_tre_em": False, "nhan_ai": "Có giọng đọc và hình tổng hợp bằng máy tính"}


def chuong(tl):
    """Mốc hồi: tối thiểu 3 hồi, mỗi hồi từ 10 giây, hồi đầu ở 0:00 đúng yêu cầu của YouTube."""
    ra = [(0.0, "Bày trận")]
    for x in tl["hud"]:
        if x["t0"] - ra[-1][0] >= max(25, tl["tong"] / 14) and x["tieu_de"] not in {s for _, s in ra}: ra.append((x["t0"], x["tieu_de"]))
    if len(ra) < 3: ra = [(0.0, "Bày trận"), (tl["tong"] / 3, "Giao phong"), (tl["tong"] * 2 / 3, "Phân định")]
    return ra


def _srt(tep):
    """Đọc SRT thành [(đầu, cuối, chữ)]."""
    gi = lambda x: sum(float(v.replace(",", ".")) * 60 ** i for i, v in enumerate(x.strip().split(":")[::-1])); ra = []
    for k in re.split(r"\n\s*\n", tep.read_text("utf-8").strip()):
        d = k.splitlines(); i = next((i for i, x in enumerate(d) if "-->" in x), None)
        if i is None: raise ValueError(f"khối thiếu mốc giờ: {k[:40]!r}")
        a, b = d[i].split("-->"); ra.append((gi(a), gi(b), " ".join(d[i + 1:]).strip()))
    return ra


def kiem_bo(ra):
    """Mỗi bản video phải đi cùng đủ ba tệp SEO: SRT khớp lời, JPG ảnh bìa, JSON tiêu đề, mô tả, từ khóa, hashtag, metadata. Trả danh sách lỗi, rỗng là đủ để đăng."""
    import cv2

    from . import doc
    ra = Path(ra); loi = []; tl = doc(ra / "timeline.json"); m = doc(ra / "manifest.json") if (ra / "manifest.json").exists() else {}
    for video in ["video.mp4", *(["ban-dang.mp4"] if m.get("ban_dang") or (ra / "ban-dang.mp4").exists() else [])]:
        srt, jpg, js, lui = BO[video]; bao = lambda x: loi.append(f"{video}: {x}"); thieu = [t for t in (video, srt, jpg, js) if not (ra / t).exists() or not (ra / t).stat().st_size]
        for t in thieu: bao(f"thiếu {t}")
        if srt not in thieu:
            try: k = _srt(ra / srt)
            except ValueError as e: bao(f"{srt} hỏng, {e}"); k = []
            chu = lambda x: " ".join(x.split())
            if k and chu(" ".join(c for *_, c in k)) != chu(" ".join(c["cau"] for c in tl["cau"])): bao(f"chữ trong {srt} không trùng lời thoại")
            if any(a >= b for a, b, _ in k) or any(x[1] > y[0] + .002 for x, y in zip(k, k[1:])): bao(f"{srt} có mốc giờ chồng nhau hoặc đi lùi")
            if k and k[-1][1] > tl["tong"] + lui + .05: bao(f"{srt} dài hơn video")
            nm = nhac_may.cong(nhac_may.cau_tu_srt((ra / srt).read_text("utf-8")) + ([doc(ra / js).get("tieu_de") or ""] if js not in thieu else []), "shorts" if tl["tong"] <= 60 else "dai")
            if not nm["dat"]: bao(f"{srt} và tiêu đề nhắc máy {nm['so_doan']} câu, mức cho phép {nm['gioi_han']}: {nm['doan'][0]['cau'][:50]}")
            lech = [c["cau"] for c in tl["cau"] if k and min(abs(a - c["dau"] - lui) for a, *_ in k) > .05]
            if lech: bao(f"{len(lech)} câu phụ đề lệch tiếng, câu đầu tiên: {lech[0][:40]}")
        if jpg not in thieu:
            im = cv2.imread(str(ra / jpg)); ngang = tl["w"] > tl["h"]
            if im is None or (ra / jpg).read_bytes()[:2] != b"\xff\xd8": bao(f"{jpg} không phải ảnh JPG đọc được")
            elif im.shape[:2] != ((720, 1280) if ngang else (1920, 1080)): bao(f"{jpg} sai khổ {im.shape[1]}x{im.shape[0]}")
            if (ra / jpg).stat().st_size > 2_000_000: bao(f"{jpg} nặng hơn 2 MB")
        if js not in thieu:
            x = doc(ra / js)
            for c in CAN:
                if x.get(c) in (None, "", [], {}): bao(f"{js} thiếu {c}")
            td, mt, tk, ht = x.get("tieu_de") or "", x.get("mo_ta") or "", x.get("tu_khoa") or [], x.get("hashtag") or []
            if len(td) > 100: bao(f"tiêu đề {len(td)} ký tự, tối đa 100")
            if len(mt.encode()) > 5000: bao("mô tả quá 5000 byte")
            if re.search(r"\b(?:phần|part)\s*\d|\d\s*/\s*\d+\s*$", td.casefold()): bao("tiêu đề ghi phần mấy: mỗi trận là một video trọn vẹn, không chia phần")
            if re.search("[<>]", td + mt): bao("tiêu đề hoặc mô tả có dấu ngoặc nhọn, YouTube không nhận")
            if (n := sum(len(t) + 2 * (" " in t) for t in tk) + max(0, len(tk) - 1)) > 500: bao(f"từ khóa dài {n} ký tự, tối đa 500")
            if len({t.casefold() for t in tk}) != len(tk): bao("từ khóa trùng nhau")
            if not 3 <= len(ht) <= 15 or any(not re.fullmatch(r"#\w+", t) for t in ht): bao("hashtag phải từ 3 tới 15 cái, viết liền")
            if [t for t in ht if t not in mt]: bao("hashtag chưa nằm trong mô tả")
            if isinstance(x.get("tep"), dict) and x["tep"] != {"video": video, "phu_de": srt, "anh_bia": jpg}: bao(f"{js} trỏ nhầm tệp")
    return loi
