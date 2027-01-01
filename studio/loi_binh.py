"""Lời bình (Commentary Engine): đọc kịch bản viết tay trong studio/kich-ban/, hoặc để skill wuxia-chess-commentator tự viết rồi chấm.

Mỗi dòng: lượt|loại|vai|câu|chỉ dẫn. Nhiều ván thì thêm mã ván ở đầu. Chi tiết: docs/STUDIO.md.
  lượt       câu này nói tới nước nào; quân trên bàn chạy tới đúng nước đó
  loại       C chuyên môn, CK nước đi kể giọng kiếm hiệp, K kiếm hiệp, X cảm xúc
  vai        ke, phan, cao
  dấu ^      đặt trước mệnh đề mà quân phải xuất phát; một câu nhiều nước thì nhiều dấu
  chỉ dẫn    mui=e2-h5 thu=.. doa=.. vong=h7,g8 nguy=g7,h7 ghim=a-b-c so=a,b,c bien=nước,nước (hoặc bien=30:nước để rẽ từ thế sau nước 30) lai=29 gan=h7,g8 toan cho=5 ten=Tên_chiêu"""
import json
import re
from pathlib import Path

import binh_luan as bl
import cham_qa as qa
import chuyen_gia
import nhac_may

from . import GOC, LoiStudio, cau_hinh
from .van import MON, di_bien, o_so

DAU = {"mui": ("mui-ten", "tan-cong"), "thu": ("mui-ten", "phong-thu"), "doa": ("duong", "de-doa"), "vong": ("vong", "muc-tieu"), "ho": ("vong", "khong-giu"), "nguy": ("nguy", "nguy"), "ghim": ("ghim", "ghim"), "so": ("so", "phoi-hop")}
KB = GOC / "studio" / "kich-ban"


def doc_chi_dan(s, mon):
    """Đổi chuỗi chỉ dẫn thành danh sách lệnh, bắt lỗi ô không có trên bàn."""
    ra = []; o = lambda x: _o(x, mon)
    for w in s.split():
        k, _, v = w.partition("=")
        if k in ("mui", "thu"): ra += [{"lenh": "dau", "loai": DAU[k][0], "kieu": DAU[k][1], "tu": o(x.split("-")[0]), "den": o(x.split("-")[1])} for x in v.split(",")]
        elif k in ("doa", "ghim"): ra += [{"lenh": "dau", "loai": DAU[k][0], "kieu": DAU[k][1], "o": [o(y) for y in x.split("-")]} for x in v.split(",")]
        elif k in ("vong", "ho", "nguy", "so"): ra.append({"lenh": "dau", "loai": DAU[k][0], "kieu": DAU[k][1], "o": [o(x) for x in v.split(",")]})
        elif k == "bien": tu, _, ns = v.rpartition(":"); ra.append({"lenh": "bien", "nuoc": ns.split(","), "tu": int(tu) if tu else None})
        elif k == "cho": ra.append({"lenh": "cho", "giay": float(v)})
        elif k == "lai": ra.append({"lenh": "lai", "luot": int(v)})
        elif k == "gan": ra.append({"lenh": "gan", "o": [o(x) for x in v.split(",")]})
        elif k == "toan": ra.append({"lenh": "toan"})
        elif k == "ten": ra.append({"lenh": "ten", "ten": v.replace("_", " ")})
        else: raise LoiStudio("lời bình", f"chỉ dẫn lạ: {w}")
    return ra


def _o(x, mon):
    if not re.fullmatch(r"[a-i]\d+", x): raise LoiStudio("lời bình", f"ô lạ: {x}")
    c, h = o_so(x, mon); C, H = (8, 8) if mon == "co-vua" else (9, 10)
    if not (0 <= c < C and 0 <= h < H): raise LoiStudio("lời bình", f"ô ngoài bàn: {x}")
    return c, h


def doc_kich_ban(tep, vans):
    """Trả danh sách câu: {'id', 'van', 'luot', 'loai', 'vai', 'cau', 'loi' (còn dấu ^), 'lenh'}, và các dòng đầu dạng '@khóa: giá trị'."""
    ds, dau, truoc, theo = [], {}, {}, {v.id: i for i, v in enumerate(vans)}
    for i, d in enumerate(Path(tep).read_text("utf-8").splitlines(), 1):
        if not d.strip() or d[0] == "#": continue
        if d[0] == "@": k, _, v = d[1:].partition(":"); dau[k.strip()] = v.strip(); continue
        o = [x.strip() for x in d.split("|")]; van = 0
        if o[0] in theo: van = theo[o[0]]; o = o[1:]
        if len(o) not in (4, 5) or not o[0].isdigit() or o[1] not in ("C", "CK", "K", "X") or o[2] not in ("ke", "phan", "cao"): raise LoiStudio("lời bình", f"{tep}, dòng {i} sai mẫu: {d}")
        luot = int(o[0]); V = vans[van]
        if luot > len(V.nuoc) or luot < truoc.get(van, 0): raise LoiStudio("lời bình", f"dòng {i}: lượt {luot} vượt quá ván hoặc đi lùi")
        truoc[van] = luot; ds.append({"id": f"C{len(ds) + 1:03d}", "van": van, "luot": luot, "loai": o[1], "vai": o[2], "loi": o[3], "cau": o[3].replace("^", ""), "lenh": doc_chi_dan(o[4], V.mon) if len(o) == 5 else []})
    if not ds: raise LoiStudio("lời bình", f"{tep} không có câu nào")
    return ds, dau


def tu_viet(vans, pts, ra, kieu, giay, ti_le="kythu", ten=None, hat=1):
    """Skill tự viết lời theo phân tích đã xác minh, thử nhiều hạt tới khi đạt. Trả (câu, điểm chấm của skill)."""
    import lam_tap
    ra = Path(ra) / "loi-tu-dong"; ra.mkdir(parents=True, exist_ok=True); so = GOC / ".cache/studio/so-cau.jsonl"; so.parent.mkdir(parents=True, exist_ok=True)
    r = lam_tap.viet_dat([_sach(p) for p in pts], ra, "shorts" if giay <= 60 else "dai", giay, bl.TI_LE[ti_le], ten, str(so)); kb = json.loads((ra / "kich-ban.json").read_text("utf-8")); theo = {v.id: i for i, v in enumerate(vans)}
    return [{"id": f"C{i + 1:03d}", "van": theo.get(c.get("van"), 0), "luot": c["luot"], "loai": c["loai"], "vai": c["vai"], "loi": c["cau"], "cau": c["cau"], "lenh": []} for i, c in enumerate(kb["cau"])], r


def _sach(p): return {k: v for k, v in p.items() if k != "may"}


def _quan_duoc_chi(c, v):
    """Tên các quân đứng đúng ô mà chỉ dẫn của câu trỏ tới. Quân úp vẫn chỉ gọi là quân úp."""
    from .hud import TEN_QUAN
    o = [x for l in c["lenh"] if l["lenh"] == "dau" for x in (l.get("o") or [l["tu"], l["den"]])]; return [TEN_QUAN[v.mon].get(q.ma, "quân úp") for x in o if (q := v.the[c["luot"]].get(x))]


def cham(ds, vans, pts, ra, kieu, ti_le="kythu"):
    """Chấm lời bằng thước của skill: không bịa nước, không lộ quân úp, đủ mở, thân, kết."""
    ra = Path(ra) / "cham-loi"; ra.mkdir(parents=True, exist_ok=True); ps = [_sach(p) for p in pts]; truoc, da, kb = {}, set(), []
    for c in ds:                                                                     # quân được chỉ tận ô bằng vong=, doa=... là quân đang được nói tới, kể cả khi nước này không đụng vào nó
        if c["luot"] and (chi := _quan_duoc_chi(c, vans[c["van"]])): i = c["luot"] - 1; n = ps[c["van"]]["nuoc"] = list(ps[c["van"]]["nuoc"]); n[i] = {**n[i], "chi": (n[i].get("chi") or []) + chi}
    for c in ds:
        p = ps[c["van"]]; x = p["nuoc"][c["luot"] - 1] if c["luot"] else None; moi = c["luot"] and (c["van"], c["luot"]) not in da; da.add((c["van"], c["luot"]))
        kb.append({"loai": c["loai"], "cau": c["cau"], "mau": bl.bam(c["cau"]), "luot": c["luot"], "vai": c["vai"], "cuong_do": cuong_do(c), "nhan": next((t for t in bl.THU_TU if t in x["nhan"]), "di") if moi else None, "van": p["id"]})
    tong = bl.dat_gio(kb, bl.CAU_HINH["tu_moi_giay"]); nv = [n["ten"] for n in cau_hinh("giao-dien")["nhan_vat"][vans[0].mon]]; bl.xuat(kb, ps, ra, tong, {"kieu": kieu, "ti_le_dat": list(bl.TI_LE[ti_le]), "khung": "1920x1080", "hat": 0, "van": [p["id"] for p in ps], "nhan_vat": nv}); r = qa.cham(ra, ps, None, False); r["lo_quan_up"] = lo_quan_up(ds, vans); r["vo_nghia"] = vo_nghia(ds); return r


def du_phong(c, vans, pts):
    """Các câu nhận định thay thế cho một câu phạm, dựng từ dữ kiện đã kiểm của đúng nước ấy. Thế đầu ván thì nói điều chắc chắn đúng: hai bên chưa ai hơn."""
    from .hud import GD
    v, p = vans[c["van"]], pts[c["van"]]; ten = [n["ten"] for n in GD["nhan_vat"][v.mon]]; i = c["luot"]
    if not i: return ["Hai bên còn nguyên quân, chưa ai dám nói mình hơn."] if not v.v.get("fen") else ["Thế cờ đã bày sẵn, giờ tới lượt người cầm quân trả lời."]
    return chuyen_gia.nhan_dinh(p["nuoc"][i - 1], v.mon, ten, f"{v.id}|{c['id']}")


def cong_nhac_may(ds, vans, pts, kieu):
    """Cổng trước khi thu giọng, cho cả ba môn: phim dài tối đa 3 câu nhắc máy, Shorts tối đa 1. Vượt thì tự viết lại mọi câu phạm rồi kiểm lại; không viết lại được thì dừng.
    Câu viết lại không trùng câu đã có trong bài. Trả phiếu kiểm kèm câu cũ, câu mới. Phân tích bằng engine bên trong không bị giới hạn."""
    truoc = nhac_may.cong([c["cau"] for c in ds], kieu); doi = []
    if not truoc["dat"]:
        co = {c["cau"] for c in ds}; ve = lambda s: {m.strip(" .!?").casefold() for m in re.split(r"[,.!?]", s) if len(m.split()) >= 4}; da_noi = set().union(*map(ve, co))
        for i, c in enumerate(ds):
            if not nhac_may.soi(c["cau"]): continue
            moi = nhac_may.viet_lai(c["loi"], sorted((x for x in du_phong(c, vans, pts) if x not in co), key=lambda x: bool(ve(x) & da_noi)))          # câu có vế chưa nói ở đâu được chọn trước
            if not moi: continue
            if "^" in c["loi"] and "^" not in moi: moi = "^" + moi          # giữ mốc quân xuất phát
            doi.append({"id": c["id"], "luot": c["luot"], "cu": c["cau"], "moi": moi.replace("^", "")}); c["loi"], c["cau"] = moi, moi.replace("^", ""); co.add(c["cau"]); da_noi |= ve(c["cau"])
            if c["loai"] == "K": c["loai"] = "C"
    r = nhac_may.cong([c["cau"] for c in ds], kieu) | {"truoc_khi_sua": truoc["so_doan"], "viet_lai": doi}
    if not r["dat"]: raise LoiStudio("cổng nhắc máy", f"còn {r['so_doan']} câu nhắc máy, mức cho phép {r['gioi_han']}: " + "; ".join(d["cau"] for d in r["doan"][:3]))
    return r


def kiem_bien(ds, vans):
    """Mọi biến minh họa phải đi được trọn vẹn bằng luật cờ, kiểm trước khi thu giọng. Cờ úp được dừng ở nước lật quân vì chưa ai biết ra gì. Trả danh sách lỗi."""
    sai = []
    for c in ds:
        v = vans[c["van"]]
        for l in c["lenh"]:
            if l["lenh"] != "bien": continue
            i = c["luot"] if l.get("tu") is None else l["tu"]
            try:
                n = len(di_bien(v, i, l["nuoc"]))
                if n < len(l["nuoc"]) and v.mon != "co-up": sai.append(f"{c['id']}: biến {','.join(l['nuoc'])} chỉ đi được {n} nước")
            except (LoiStudio, ValueError, KeyError, IndexError) as e: sai.append(f"{c['id']}: {e}")
    return sai


def vo_nghia(ds):
    """Câu ghép mẫu hỏng: ô trống chưa điền, hoặc điền chữ 'quân úp' vào chỗ phải là tên quân. Rỗng là sạch."""
    return [f"{c['id']}: {c['cau']}" for c in ds if re.search(r"[{}]|\bNone\b|(?:bên trong là|thật ra là|hóa ra là?|đó là|thì là|thân phận|lật ra|hiện nguyên hình là?) quân úp|\s[,.]|\bở Ván\b", c["cau"])]


_SO = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7}


def _hop_le(v, i):
    """Mọi nước hợp lệ tại thế i, trả [(nước, có phải chiếu hết không)]. Cờ úp: chỉ xét bàn công khai, nước lật quân tính là không biết trước."""
    from dau_truong import co_up as U

    from .don_the import _ban90
    if v.mon == "co-up":
        ben = v.toi_luot(i); b = _ban90(v.the[i]); return [((a, z), _het_up(U, b, a, z, ben)) for a, z in U.cac_nuoc(b, ben)]
    return _hop_le_fen("xiangqi" if v.mon == "co-tuong" else "chess", v.fen[i])


def _het_up(U, b, a, z, ben):
    if b[a] in "Xx": return False
    c = b[:]; c[z], c[a] = c[a], "."; return U.bi_chieu(c, 1 - ben) and next(U.cac_nuoc(c, 1 - ben), None) is None


def _hop_le_fen(bt, fen):
    import pyffish as sf
    return [(m, bool(sf.gives_check(bt, f, [])) and not sf.legal_moves(bt, f, [])) for m in sf.legal_moves(bt, fen, []) for f in [sf.get_fen(bt, fen, [m])]]


def _doa_het(v, i):
    """Tại thế i có bên nào chiếu hết được ngay không: bên tới lượt, hoặc bên kia nếu bên tới lượt bỏ trống một nước."""
    if any(h for _, h in _hop_le(v, i)): return True
    if v.mon == "co-up":
        from dau_truong import co_up as U

        from .don_the import _ban90
        ben = v.toi_luot(i); b = _ban90(v.the[i]); return not U.bi_chieu(b, ben) and any(_het_up(U, b, a, z, 1 - ben) for a, z in U.cac_nuoc(b, 1 - ben))
    import pyffish as sf
    bt = "xiangqi" if v.mon == "co-tuong" else "chess"; p = v.fen[i].split(); p[1] = "b" if p[1] == "w" else "w"; p[3] = "-"; return not sf.gives_check(bt, v.fen[i], []) and any(h for _, h in _hop_le_fen(bt, " ".join(p)))


def noi_qua(ds, vans, pts=None):
    """Câu khẳng định điều kiểm được bằng luật mà sai: 'chỉ còn một đường', 'một nước nữa là chiếu bí', 'hai nước nữa là chiếu hết'. Rỗng là sạch."""
    loi = []
    for c in ds:
        v, i, s = vans[c["van"]], c["luot"], c["cau"].casefold(); so = lambda w: int(w) if w.isdigit() else _SO[w]
        if re.search(r"chỉ còn (?:đúng |duy nhất )?(?:một|1) (?:đường|nước|lối)\b", s):
            n = len(_hop_le(v, i - 1 if "^" in c["loi"] and i else i))
            if n != 1: loi.append(f"{c['id']} nói chỉ còn một đường, thật ra có {n} nước đi được: {c['cau']}")
        if m := re.search(rf"\b({'|'.join(_SO)}|\d) nước nữa[^.!?]{{0,30}}(?:chiếu (?:bí|hết)|hết ván|kết liễu)", s):
            n = so(m[1]); x = pts[c["van"]]["nuoc"] if pts and pts[c["van"]].get("may") else []; het = x[i].get("het_trong") if i < len(x) else None
            if not (n == 1 and _doa_het(v, i) or het and abs(het) <= n): loi.append(f"{c['id']} nói {m[1]} nước nữa là hết, máy không thấy đòn đó: {c['cau']}")
    return loi


def lo_quan_up(ds, vans):
    """Câu nào nêu tên quân sắp lật trước khi nó lật, hoặc gọi tên quân bị bắt lúc còn úp. Rỗng là sạch."""
    from .hud import TEN_QUAN
    loi = []
    for c in ds:
        v = vans[c["van"]]
        if v.mon != "co-up": continue
        s = c["cau"].casefold()
        for m in re.finditer(r"(?:lật ra|hóa ra|hiện nguyên hình|lộ ra|té ra|thì ra)\s+(?:là\s+|một\s+|con\s+|quân\s+)*(xe|pháo|mã|tốt|sĩ|tượng)\b", s):
            if not any(n.lat and TEN_QUAN["co-up"][n.lat].casefold() == m[1] for n in v.nuoc[:c["luot"]]): loi.append(f"{c['id']}: nói lật ra {m[1]} khi trên bàn chưa lật")
        if re.search(r"(?:quân úp|úp)[^.,!?]{0,24}(?:thật ra|chính là|vốn là)\s+(?:một\s+|con\s+)?(xe|pháo|mã|tốt|sĩ|tượng)", s): loi.append(f"{c['id']}: gọi tên quân còn úp")
    return loi


def cuong_do(c): return 3 if c["vai"] == "cao" else 2 if c["luot"] and c["loai"] != "K" else 1


def so_tu(s): return len(re.findall(r"\w+", s))
def ten_mon(v): return MON[v.mon]
