"""SEO cho YouTube (SEO Generator). Chỉ dùng dữ kiện của chính ván cờ. Không nhắc tên giọng đọc, tên tệp, số liệu nội bộ."""
import re

from . import cau_hinh
from .don_the import TEN
from .hud import GD
from .van import MON

TU_KHOA = {"co-vua": ["cờ vua", "bình luận cờ vua", "ván cờ vua hay", "học cờ vua", "chiến thuật cờ vua", "chess tiếng Việt"], "co-tuong": ["cờ tướng", "bình luận cờ tướng", "cờ tướng hay", "ván cờ tướng đỉnh cao", "chiến thuật cờ tướng", "cờ tướng Việt Nam"], "co-up": ["cờ úp", "bình luận cờ úp", "cờ úp hay", "luật cờ úp", "chiến thuật cờ úp", "jieqi"]}
KENH = cau_hinh("kenh")
the = lambda s: "#" + re.sub(r"[^\wÀ-ỹ]", "", s.title())


def _g(s): s = int(s); return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _bia(dau, tl): return " ".join(dau.get("bia", tl["tieu_de"]).replace("|", " ").split())


def viet(vans, tl, dau, dons, kieu):
    v = vans[0]; mon = MON[v.mon]; nguoi = f"{v.ben[0]} – {v.ben[1]}" if v.ben else ""; ngan = tl["tong"] <= 180 and tl["h"] > tl["w"]; ten_don = list(dict.fromkeys(TEN[d] for d in dons if d in TEN and d not in ("chieu", "sai-lam", "xuat-sac", "sat-cuc", "thi-quan")))[:4]
    td = dau.get("seo_tieu_de") or f"{tl['tieu_de']}: {mon.lower()} {nguoi or 'kịch chiến'}"; td = td if len(td) <= 92 else td[:92].rsplit(" ", 1)[0]; kq = {"1-0": f"Bên đi trước thắng", "0-1": "Bên đi sau thắng", "1/2-1/2": "Hai bên hòa"}.get(v.kq, "Ván chưa ngã ngũ"); ben = GD["nhan_vat"][v.mon]
    mo = [f"{tl['tieu_de']}: một ván {mon.lower()} kể theo giọng kiếm hiệp.", ""]
    if dau.get("dang") == "bay": mo = [f"{tl['tieu_de']}: một biến {mon.lower()} kể theo giọng kiếm hiệp.", "", "Đây là biến lý thuyết để học, không phải ván đấu thật."]
    elif dau.get("dang") == "the": mo = [f"{tl['tieu_de']}: một thế {mon.lower()} kể theo giọng kiếm hiệp.", "", *([f"{v.giai}. Kỳ phổ dừng ở thế này, các nước sau do máy tính tìm ra."] if (v.giai or "").startswith("Thế cuối ván") else ["Đây là thế minh họa, không phải ván đấu thật."])]
    elif v.ben: mo += [f"Kỳ thủ: {ben[0]['phe'].lower()} {v.ben[0]}, {ben[1]['phe'].lower()} {v.ben[1]}."]
    elif v.may: mo += ["Đây là ván máy đấu máy. Máy chỉ thấy những quân đã lật, giống như người chơi thật."]
    if dau.get("dang") not in ("bay", "the"):
        if v.giai: mo += [f"Trận đấu: {v.giai}."]
        mo += [f"Kết quả: {kq.lower()} sau {(len(v.nuoc) + 1) // 2} hiệp."]
    if ten_don: mo += [f"Đòn xuất hiện trong ván: {', '.join(t[0].lower() + t[1:] for t in ten_don)}."]
    ch = chuong(tl) if tl["tong"] >= 180 else []
    if ch: mo += ["", "Các hồi:"] + [f"{_g(t)} {s}" for t, s in ch]
    if v.mon == "co-up": mo += ["", "Luật cờ úp: hai Tướng ngửa, 30 quân còn lại úp và xáo. Quân úp đi theo ô nó đứng, đi xong mới lật ra quân thật."]
    if dau.get("mot_nguon"): mo += ["", "Kỳ phổ ván này theo một nguồn."]
    mo += ["", ("Nước đi được kiểm bằng luật cờ và engine. " if dau.get("dang") in ("bay", "the") else "Nước đi giữ đúng kỳ phổ. ") + "Tên chiêu và nhân vật là hư cấu của kênh. Giọng đọc và hình do máy tính tạo ra.", "", "Bật phụ đề (CC) nếu bạn xem không có tiếng.", "", f"{KENH['ten']}: cờ tướng, cờ úp, cờ vua kể theo giọng kiếm hiệp. {KENH['link']}"]
    the_ = list(dict.fromkeys([the(mon), KENH["the"], "#BinhLuanCo", *([the(v.ben[1] if v.kq == "0-1" else v.ben[0])] if v.ben else []), *(["#Shorts"] if ngan else [])]))
    return {"tieu_de": td, "tieu_de_phu": [f"{tl['tieu_de']} | {mon} {nguoi}".strip()[:95], f"{_bia(dau, tl)} | Bình luận {mon.lower()}"[:95]], "mo_ta": "\n".join(mo + ["", " ".join(the_)]), "tu_khoa": list(dict.fromkeys([*([dau["tu_khoa"]] if dau.get("tu_khoa") else []), *TU_KHOA[v.mon], *(v.ben or []), *[f"{mon.lower()} {t.lower()}" for t in ten_don], tl["tieu_de"].lower(), "cờ kiếm hiệp", KENH["ten"].lower()]))[:25], "hashtag": the_, "chuong": [{"t": _g(t), "ten": s} for t, s in ch],
            "thumbnail": {"chu_lon": _bia(dau, tl), "chu_nho": dau.get("bia_phu", "")}, "binh_luan_ghim": f"{tl['cau'][-1]['cau']} Để lại nước bạn chọn ở dưới, video sau mình bình ván được nhiều người gọi tên nhất.",
            "bai_cong_dong": f"{tl['cau'][0]['cau']} Ván này có một nước đổi cả cục diện ở hiệp {(int(dau.get('bia_luot', tl['cau'][len(tl['cau']) // 2]['luot'])) + 1) // 2}. Theo bạn đó là nước cao tay hay liều mạng?", "ngon_ngu": "vi", "danh_muc": "Trò chơi", "danh_cho_tre_em": False, "nhan_ai": "Có giọng đọc và hình tổng hợp bằng máy tính"}


def chuong(tl):
    """Mốc hồi: tối thiểu 3 hồi, mỗi hồi từ 10 giây, hồi đầu ở 0:00 đúng yêu cầu của YouTube."""
    ra = [(0.0, "Bày trận")]
    for x in tl["hud"]:
        if x["t0"] - ra[-1][0] >= max(25, tl["tong"] / 14): ra.append((x["t0"], x["tieu_de"]))
    if len(ra) < 3: ra = [(0.0, "Bày trận"), (tl["tong"] / 3, "Giao phong"), (tl["tong"] * 2 / 3, "Phân định")]
    return ra
