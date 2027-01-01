"""Ba kiểu video máy tự soạn không cần skill viết truyện: giải đố, phân tích thế, tuyển tập. Mọi câu dựng từ dữ kiện engine và luật."""
import chuyen_gia as cg

from . import LoiStudio, don_the
from .hud import GD, TEN_QUAN
from .loi_binh import doc_chi_dan
from .phan_tich import cua_thang
from .van import o_ten

TB = {"co-vua": "Vua", "co-tuong": "Tướng", "co-up": "Tướng"}


def _c(ds, van, luot, loai, vai, loi, lenh="", mon="co-vua"): ds.append({"id": f"C{len(ds) + 1:03d}", "van": van, "luot": luot, "loai": loai, "vai": vai, "loi": loi, "cau": loi.replace("^", ""), "lenh": doc_chi_dan(lenh, mon)})


def _the_tran(van, pt, i, hat=0):
    """Một câu nhận định thế cờ sau nước i bằng giọng người bình, kèm lý do nhìn thấy trên bàn nếu có. Không đọc số, không nhắc máy."""
    if not i or pt["nuoc"][i - 1].get("wr1") is None: return None
    x = pt["nuoc"][i - 1]; ten = [v["ten"] for v in GD["nhan_vat"][van.mon]]; return next(iter(cg.nhan_dinh(x, van.mon, ten, f"{van.id}|{hat}", cg.muc(x["wr1"]))), None)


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
    _c(ra, 0, i - 1, "K", "cao", f"Thử tài kỳ thủ! {nv['ten']} tới lượt, và có một nước đổi hẳn cục diện.", mon=m)
    _c(ra, 0, i - 1, "C", "ke", f"Gợi ý: hãy nhìn {k} đối phương trước." if n.chieu or n.het else "Gợi ý: hãy nhìn quân nào của đối phương đang đứng lẻ.", f"vong={o_ten(van.o_tuong(i - 1, 1 - n.ben), m)}" if n.chieu or n.het else "", m)
    _c(ra, 0, i - 1, "K", "ke", "Bạn có năm giây.", "cho=5", m); _c(ra, 0, i, "CK", "cao", f"Đáp án: ^{n.ten}!", "", m)
    if het: _c(ra, 0, i, "C", "ke", "Chiếu hết. Trận đấu khép lại." if m == "co-vua" else "Chiếu bí. Trận đấu khép lại.", "", m)
    elif ten: _c(ra, 0, i, "C", "phan", f"Đòn này gọi là {ten[0].lower()}, và {q} chính là mũi gươm.", "", m)
    p = cua_thang(pt, i)
    if p is not None and not het and (s := _the_tran(van, pt, i)): _c(ra, 0, i, "C", "phan", s, "", m)
    _c(ra, 0, i, "K", "ke", "Bạn tìm ra trong mấy giây?", "", m); return ra, {"tieu_de": "Thử Tài Kỳ Thủ", "bia": "Một Nước Đổi Cục Diện", "bia_luot": str(i)}


def _so_quan(van, i, ta):
    """Câu kiểm quân của bên ta tại thế i, chỉ đếm quân đã ngửa. Cờ úp còn quân úp trên bàn thì không so, vì chưa ai biết hơn thua."""
    t = van.the[i]; ten = TEN_QUAN[van.mon]; hon, kem = [], []; so = "không một hai ba bốn năm sáu bảy tám".split()
    if any(q.ma == "X" for q in t.values()): return None
    for ma in sorted({q.ma for q in t.values()} - {"K"}, key=lambda m: -don_the.pp.GIA[van.mon].get(m, 0)):
        d = sum((q.ben == ta) - (q.ben != ta) for q in t.values() if q.ma == ma)
        if d: (hon if d > 0 else kem).append(f"{so[abs(d)]} {ten[ma]}")
    return " và ".join(x for x in (f"hơn {', '.join(hon)}" if hon else "", f"kém {', '.join(kem)}" if kem else "") if x)


def phan_tich_the(van, pt, luot=None):
    """Mổ một thế cờ: kiểm quân, cửa thắng, nước đã đi, nước máy khuyên chạy trên bàn giả định, vài nước đáp thật, rồi kết quả.
    Không chọn lượt thì lấy sai lầm nặng nhất. Chọn lượt thì khen hay chê theo đúng số của engine ở nước đó."""
    n = pt["nuoc"]; cho = [x["stt"] for x in n if "sai" in x["nhan"] and x.get("tot")]; i = luot or (max(cho, key=lambda k: n[k - 1]["p0"] - n[k - 1]["p1"]) if cho else None); L = len(van.nuoc)
    if not i: raise LoiStudio("lời bình", f"ván {van.id} không có sai lầm nào engine xác nhận để phân tích, hãy chọn nước bằng --luot")
    if not 1 <= i <= L: raise LoiStudio("lời bình", f"ván {van.id} chỉ có {L} nước")
    m = van.mon; ten = lambda b: GD["nhan_vat"][m][b]["ten"]; x = n[i - 1]
    if x.get("p0") is None or x.get("p1") is None: raise LoiStudio("lời bình", "phân tích thế cần engine, chưa cài engine cho môn này")
    ta = x["ben"]; a, b = ten(ta), ten(1 - ta); pc = lambda v: max(1, min(99, round(100 * v))); hiep = lambda k: (k + 1) // 2; ra = []; them = lambda l, loai, vai, s, lenh="": _c(ra, 0, l, loai, vai, s, lenh, m)
    p0, p1 = pc(x["p0"]), pc(x["p1"]); dung = x.get("tot") == x["m"]; sai = not dung and p0 - p1 >= 10; up = m == "co-up" and van.the[i - 1][van.nuoc[i - 1].tu].ma == "X"; quan = _so_quan(van, i - 1, ta)
    them(i - 1, "K", "cao", f"Dừng ván lại ở hiệp {hiep(i)}. Gươm đã tuốt khỏi vỏ, cả sân nín thở chờ {a} ra tay.")
    them(i - 1, "C", "phan", "Còn quân úp trên bàn, nên chưa ai dám nói mình hơn quân." if quan is None else f"Kiểm quân trước đã: {a} đang {quan}." if quan else "Kiểm quân trước đã: hai bên ngang nhau từng món một.")
    if s := _the_tran(van, pt, i - 1): them(i - 1, "C", "phan", s)
    them(i, "CK", "cao", f"{a} chọn ^{x['ten']}.")
    if sai: them(i, "C", "phan", "Một bước hụt chân. Đang cầm thế hơn mà tự tay đánh rơi." if p0 >= 58 else "Một bước hụt chân. Đang cân sức mà thành kẻ bị dồn." if p0 >= 42 else "Một bước hụt chân. Thế đã khó, từ đây càng khó gỡ.")
    elif dung: them(i, "C", "phan", "Không có nước nào hay hơn thế. " + ("Thế trận giữ nguyên, không rơi một nhịp." if abs(p1 - p0) < 10 else f"Và thế của {a} sáng lên trông thấy." if p1 > p0 else "Chỉ tiếc là đối phương cũng có sẵn câu trả lời."))
    else: them(i, "C", "phan", f"Chưa phải nước đẹp nhất, nhưng {a} vẫn giữ được phần hơn." if p1 >= 58 else f"Chưa phải nước đẹp nhất, nhưng {a} vẫn đứng vững." if p1 >= 42 else f"Nước này không cứu được thế của {a}, nhưng cũng chưa làm nó tệ thêm.")
    if dung and "thi" in x["nhan"] and x.get("mat") and x["mat"] != "quân úp": them(i, "K", "ke", f"Dâng một {x['mat']} cho địch mà mặt không đổi sắc, vì cái giá đã tính xong từ trước.")
    if not dung and x.get("ten_tot") and not up: them(i, "C", "phan", f"{'Lẽ ra nên đi' if sai else 'Gọn hơn một chút là'} ^{x['ten_tot']}.", f"bien={i - 1}:{x['tot']}")
    noi = ["đáp lại bằng", "tiếp chiêu", "không chịu lùi", "đi thêm"]; cuoi = min(L, i + 4)
    for k in range(i + 1, cuoi + 1):
        y = n[k - 1]; c = ten(y["ben"]); tut = pc(y["p0"]) - pc(y["p1"]) if y.get("p0") is not None and y.get("p1") is not None else 0; duoi = ", và lại hụt thêm một nhịp" if tut >= 10 and y.get("tot") != y["m"] else ", đúng nước phải đi" if y.get("tot") == y["m"] and k == i + 1 else ""
        them(k, "CK", "ke", f"{c} {noi[(k - i - 1) % 4]}, ^{y['ten']}{duoi}." if noi[(k - i - 1) % 4] != "đáp lại bằng" else f"{c} đáp lại bằng ^{y['ten']}{duoi}.")
    q2 = _so_quan(van, cuoi, ta)
    if quan is not None and q2 is not None and q2 != quan: them(cuoi, "C", "phan", f"Kiểm quân lần nữa: {a} giờ {q2}." if q2 else "Kiểm quân lần nữa: hai bên lại ngang nhau.")
    if L > cuoi: kq = {"1-0": 0, "0-1": 1}.get(van.kq); them(L, "C", "ke", f"^{ten(kq)} thắng ở hiệp {hiep(L)}." if kq is not None else f"^Ván cờ hòa ở hiệp {hiep(L)}.")
    them(L if L > cuoi else ra[-1]["luot"], "K", "ke", "Sai một ly, đi một dặm. Còn bạn, bạn sẽ chọn nước nào?" if sai else "Ở thế này, bạn có dám đi đúng nước ấy không?")
    return ra, {"tieu_de": "Một Bước Hụt Chân" if sai else f"Mổ Thế Hiệp {hiep(i)}", "bia": "Một Nước | Mất Cả Trận" if sai else f"Mổ Thế Cờ | Hiệp {hiep(i)}", "bia_luot": str(i)}


def tuyen_tap(vans, pts, can=9):
    """Gom nước hay nhất của các ván, đếm ngược tới nước hay nhất. Ít ván thì mỗi ván lấy thêm nước, miễn nước đó thật sự có đòn."""
    kho = [[(d, iv, i, dons) for d, i, dons in nuoc_hay(v, p)] for iv, (v, p) in enumerate(zip(vans, pts))]; ds = []; k = 0
    while len(ds) < can and any(len(x) > k for x in kho): ds += [x[k] for x in kho if len(x) > k]; k += 1
    if not ds: raise LoiStudio("lời bình", "không ván nào có nước đủ rõ")
    ds = sorted(ds, key=lambda x: (x[0], x[1], x[2]))[-can:]; hang = {id(x): r for r, x in enumerate(reversed(ds), 1)}; ds = sorted(ds, key=lambda x: (max(y[0] for y in ds if y[1] == x[1]), x[1], x[2])); ra = []; truoc = None          # cùng một ván thì kể theo thứ tự nước, ván nào có nước hay nhất để cuối
    for x in ds:
        _, iv, i, dons = x; v = vans[iv]; n = v.nuoc[i - 1]; m = v.mon; nv = GD["nhan_vat"][m][n.ben]["ten"]; p = pts[iv]["nuoc"][i - 1]; c = lambda *a, lenh="": _c(ra, iv, *a, lenh, m)
        if iv != truoc: c(i - 1, "K", "ke", f"{v.ben[0]} gặp {v.ben[1]}{', ' + v.giai if v.giai else ''}." if v.ben else ("Một ván máy đấu máy, và máy cũng không được nhìn trộm quân úp." if m == "co-up" else "Một ván máy đấu máy.") if truoc is None else "Sang một ván khác, hai tay cờ khác."); truoc = iv
        c(i - 1, "C", "ke", f"Hiệp {(i + 1) // 2}, tới lượt {nv}. Nước xếp hạng {hang[id(x)]} trong tập này."); c(i, "CK", "cao", f"{nv} ra chiêu: ^{n.ten}!"); ten = [d["ten"] for d in dons if d["don"] not in ("chieu", "xuat-sac", "sat-cuc", "thi-quan")]
        c(i, "C", "phan", ("Chiếu hết. Trận đấu khép lại." if m == "co-vua" else "Chiếu bí. Trận đấu khép lại.") if n.het else f"Tên đòn: {ten[0].lower()}." if ten else "Thí quân đúng lúc, và không có nước nào hay hơn.")
        if not n.het and p.get("p1") is not None:          # trên 97 phần trăm thì ngã ngũ rồi, đọc số mãi chỉ thêm nhàm
            pt_ = max(1, min(99, round(100 * p["p1"]))); c(i, "C", "phan", _the_tran(v, pts[iv], i, hang[id(x)]) or "Thế trận vẫn còn để ngỏ.") if pt_ < 97 else c(i, "K", "ke", ("Từ đây đối phương chỉ còn chống đỡ.", "Đòn ra rồi, đường lui của địch cũng khép lại.", "Thế trận ngã ngũ, chỉ còn chờ tiếng trống thu quân.")[hang[id(x)] % 3])
    _c(ra, ds[-1][1], ds[-1][2], "K", "ke", "Bạn chấm nước nào đứng đầu?", mon=vans[ds[-1][1]].mon); nhat = next(x for x in ds if hang[id(x)] == 1); return ra, {"tieu_de": "Những Nước Cờ Để Đời", "bia": f"{len(ds)} Nước Cờ | Để Đời", "bia_luot": str(nhat[2]), "bia_van": nhat[1]}
