"""Ba kiểu video máy tự soạn không cần skill viết truyện: giải đố, phân tích thế, tuyển tập. Mọi câu dựng từ dữ kiện engine và luật."""
from . import LoiStudio, don_the
from .hud import GD, TEN_QUAN
from .loi_binh import doc_chi_dan
from .phan_tich import cua_thang
from .van import o_ten

TB = {"co-vua": "Vua", "co-tuong": "Tướng", "co-up": "Tướng"}


def _c(ds, van, luot, loai, vai, loi, lenh="", mon="co-vua"): ds.append({"id": f"C{len(ds) + 1:03d}", "van": van, "luot": luot, "loai": loai, "vai": vai, "loi": loi, "cau": loi.replace("^", ""), "lenh": doc_chi_dan(lenh, mon)})


def nuoc_hay(van, pt):
    """Các nước đáng kể nhất: chiếu hết, thí quân đúng, đòn đôi, xiên; điểm cao đứng trước."""
    d = {"chieu-het": 5, "xuat-sac": 5, "phan-sat": 6, "xien": 3, "don-doi": 3, "chieu-doi": 4, "lat-manh": 2, "ma-ngoa-tao": 3, "song-phao": 3}; ra = []
    for i in range(3, len(van.nuoc) + 1):
        n = pt["nuoc"][i - 1]; ds = don_the.nhan_don(van, i, pt); diem = sum(d.get(x["don"], 0) for x in ds)
        if diem and n.get("tot") == n["m"] and not (van.mon == "co-up" and van.nuoc[i - 1].lat): ra.append((diem, i, ds))
    return sorted(ra, key=lambda x: (-x[0], x[1]))


def giai_do(van, pt, luot=None):
    """Bày thế, cho người xem 5 giây, rồi giải bằng đúng nước đã đi trong ván (cũng là nước engine chọn)."""
    hay = nuoc_hay(van, pt)
    if luot: hay = [h for h in hay if h[1] == luot] or hay
    if not hay: raise LoiStudio("lời bình", f"ván {van.id} không có nước nào đủ rõ để làm câu đố")
    _, i, ds = hay[0]; n = van.nuoc[i - 1]; nv = GD["nhan_vat"][van.mon][n.ben]; k = TB[van.mon]; q = TEN_QUAN[van.mon][n.quan.ma]; ra = []; m = van.mon; het = any(d["don"] == "chieu-het" for d in ds); ten = [d["ten"] for d in ds if d["don"] not in ("chieu", "xuat-sac", "sat-cuc", "thi-quan")]
    _c(ra, 0, i - 1, "K", "cao", f"Thử tài kỳ thủ! {nv['ten']} tới lượt, và chỉ một nước là đổi cục diện.", mon=m)
    _c(ra, 0, i - 1, "C", "ke", f"Gợi ý: hãy nhìn {k} đối phương trước." if n.chieu or n.het else "Gợi ý: hãy nhìn quân nào của đối phương đang đứng lẻ.", f"vong={o_ten(van.o_tuong(i - 1, 1 - n.ben), m)}" if n.chieu or n.het else "", m)
    _c(ra, 0, i - 1, "K", "ke", "Bạn có năm giây.", "cho=5", m); _c(ra, 0, i, "CK", "cao", f"Đáp án: ^{n.ten}!", "", m)
    if het: _c(ra, 0, i, "C", "ke", "Chiếu hết. Trận đấu khép lại." if m == "co-vua" else "Chiếu bí. Trận đấu khép lại.", "", m)
    elif ten: _c(ra, 0, i, "C", "phan", f"Đòn này gọi là {ten[0].lower()}, và {q} chính là mũi gươm.", "", m)
    p = cua_thang(pt, i)
    if p is not None and not het: p = p if n.ben == 0 else 1 - p; _c(ra, 0, i, "C", "phan", f"Từ đây {nv['ten']} nắm {round(100 * min(p, .99))} phần trăm cửa thắng.", "", m)
    _c(ra, 0, i, "K", "ke", "Bạn tìm ra trong mấy giây?", "", m); return ra, {"tieu_de": "Thử Tài Kỳ Thủ", "bia": "Một Nước Đổi Cục Diện", "bia_luot": str(i)}


def phan_tich_the(van, pt, luot=None):
    """Mổ một bước ngoặt: nước đã đi, nước máy khuyên chạy trên bàn giả định, rồi trở lại ván thật."""
    n = pt["nuoc"]; cho = [x["stt"] for x in n if "sai" in x["nhan"] and x.get("tot")]; i = luot or (max(cho, key=lambda k: n[k - 1]["p0"] - n[k - 1]["p1"]) if cho else None)
    if not i: raise LoiStudio("lời bình", f"ván {van.id} không có sai lầm nào engine xác nhận để phân tích")
    x = n[i - 1]; m = van.mon; a, b = GD["nhan_vat"][m][x["ben"]]["ten"], GD["nhan_vat"][m][1 - x["ben"]]["ten"]; ra = []; pc = lambda v: max(1, min(99, round(100 * v))); up = m == "co-up" and van.the[i - 1][van.nuoc[i - 1].tu].ma == "X"
    _c(ra, 0, i - 1, "K", "cao", f"Một nước cờ, một bước hụt. {a} sắp tự tay đánh rơi trận này.", mon=m); _c(ra, 0, i - 1, "C", "phan", f"Trước nước đi, {a} còn {pc(x['p0'])} phần trăm cửa thắng.", mon=m); _c(ra, 0, i, "CK", "cao", f"{a} chọn ^{x['ten']}.", "", m); _c(ra, 0, i, "C", "phan", f"Cửa thắng rơi xuống {pc(x['p1'])} phần trăm.", "", m)
    if x.get("ten_tot") and not up: _c(ra, 0, i, "C", "phan", f"Lẽ ra nên đi ^{x['ten_tot']}.", f"bien={i - 1}:{x['tot']}", m)
    if i < len(van.nuoc):
        y = van.nuoc[i]; _c(ra, 0, i + 1, "CK", "cao", f"{b} không bỏ lỡ: ^{y.ten}!", "", m)
    if len(van.nuoc) > i + 1: kq = {"1-0": 0, "0-1": 1}.get(van.kq); _c(ra, 0, len(van.nuoc), "C", "ke", f"^{GD['nhan_vat'][m][kq]['ten']} thắng ở hiệp {(len(van.nuoc) + 1) // 2}." if kq is not None else f"^Ván cờ hòa ở hiệp {(len(van.nuoc) + 1) // 2}.", "", m)
    _c(ra, 0, len(van.nuoc) if len(van.nuoc) > i + 1 else ra[-1]["luot"], "K", "ke", "Sai một ly, đi một dặm. Còn bạn, bạn sẽ chọn nước nào?", "", m); return ra, {"tieu_de": "Một Bước Hụt Chân", "bia": "Một Nước Mất Cả Trận", "bia_luot": str(i)}


def tuyen_tap(vans, pts, moi_van=1):
    """Mỗi ván lấy nước hay nhất, đếm ngược từ hay ít tới hay nhiều."""
    ds = []
    for iv, (v, p) in enumerate(zip(vans, pts)): ds += [(d, iv, i, dons) for d, i, dons in nuoc_hay(v, p)[:moi_van]]
    if not ds: raise LoiStudio("lời bình", "không ván nào có nước đủ rõ")
    ds = sorted(ds)[-10:]; ra = []
    for k, (_, iv, i, dons) in enumerate(ds):
        v = vans[iv]; n = v.nuoc[i - 1]; nv = GD["nhan_vat"][v.mon][n.ben]["ten"]; ai = f"{v.ben[n.ben]} cầm quân {('Trắng', 'Đen')[n.ben] if v.mon == 'co-vua' else ('Đỏ', 'Đen')[n.ben]}." if v.ben else "Một ván máy đấu máy."
        _c(ra, iv, i - 1, "K", "ke", f"Nước thứ {len(ds) - k}. {ai}", mon=v.mon); ten = [d["ten"] for d in dons if d["don"] not in ("chieu", "xuat-sac", "sat-cuc", "thi-quan")]; _c(ra, iv, i, "CK", "cao", f"{nv} ra chiêu: ^{n.ten}!", "", v.mon); _c(ra, iv, i, "C", "phan", f"Tên đòn: {ten[0].lower()}." if ten else "Thí quân đúng lúc, máy cũng chọn đúng nước này.", "", v.mon)
    _c(ra, ds[-1][1], ds[-1][2], "K", "ke", "Bạn chấm nước nào đứng đầu?", mon=vans[ds[-1][1]].mon); return ra, {"tieu_de": "Những Nước Cờ Để Đời", "bia": f"{len(ds)} Nước Cờ Để Đời", "bia_luot": str(ds[-1][2]), "bia_van": ds[-1][1]}
