"""Thế cờ và trọng tài (Game State Manager, Rules Validator).

Van đi lại cả ván bằng đúng thư viện luật của từng môn (Fairy-Stockfish cho cờ tướng, cờ vua; dau_truong.co_up cho cờ úp), đồng thời
theo dõi từng quân bằng mã số riêng để dựng hình. Sau mỗi nước, bàn theo mã số phải trùng bàn của trọng tài, lệch một ô là dừng.
Cờ úp: quân chưa lật chỉ mang mã 'X'. Danh tính thật nằm trong trọng tài, không bao giờ vào Quan, Nuoc hay moves.json."""
import re
import json
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import phan_tich as pp
from dau_truong import co_up as U
from dau_truong.tro_choi import SaiLuat

from . import GOC, LoiStudio

COT = "abcdefghi"
CO_BAN = {"co-vua": (8, 8), "co-tuong": (9, 10), "co-up": (9, 10)}
MON = {"co-vua": "Cờ vua", "co-tuong": "Cờ tướng", "co-up": "Cờ úp"}
PHE = {"co-vua": ("Trắng", "Đen"), "co-tuong": ("Đỏ", "Đen"), "co-up": ("Đỏ", "Đen")}


@dataclass(frozen=True)
class Quan:
    so: int          # mã số riêng, giữ nguyên suốt ván
    ma: str          # K Q R B N P (cờ vua), K A B N R C P (cờ tướng), X là quân úp
    ben: int         # 0 đi trước


@dataclass
class Nuoc:
    stt: int
    ben: int
    m: str
    ten: str
    tu: tuple
    den: tuple
    quan: Quan
    bat: Quan | None = None
    o_bat: tuple | None = None        # khác ô đến khi bắt Tốt qua đường
    lat: str | None = None            # cờ úp: mã quân vừa lộ ra
    xs: int | None = None             # cờ úp: cửa lật ra đúng quân đó, phần trăm
    phong: str | None = None
    xe: tuple | None = None           # nhập thành: (mã số Xe, ô từ, ô đến)
    chieu: bool = False
    het: bool = False
    dac_biet: list = field(default_factory=list)


def o_so(s, mon):
    """'e4' thành (cột, hàng) đếm từ 0, hàng 0 là hàng cuối của bên đi trước."""
    return COT.index(s[0]), int(s[1:]) - (0 if mon == "co-up" else 1)


def o_ten(o, mon): return COT[o[0]] + str(o[1] + (0 if mon == "co-up" else 1))


def ban_trong_tai(b):
    """Bàn hiện tại theo trọng tài: {(cột, hàng): (mã, bên)}."""
    if b.mon == "co-up": return {(i % 9, i // 9): ("X" if p in "Xx" else p.upper(), int(p.islower())) for i, p in enumerate(b.v.b) if p != "."}
    return {o_so(o, b.mon): (p.strip("+").upper(), int(p.strip("+").islower())) for o, p in b.doc_ban(b.v.fen()).items()}


class Van:
    """Một ván đã kiểm luật. the[i] là thế sau nước thứ i (the[0] là thế đầu), nuoc[i - 1] là nước thứ i."""

    def __init__(s, tep, ma=None, mon=None):
        s.tep = Path(tep); v = pp.doc(str(tep), mon, ma); s.v, s.mon, s.id = v, v["mon"], str(v["id"])
        if s.mon not in CO_BAN: raise LoiStudio("kỳ phổ", f"studio chưa vẽ môn {s.mon}")
        s.cot, s.hang = CO_BAN[s.mon]; s.ben, s.may, s.giai, s.kq, s.ghi_chu = v["ben"], v["may"], v["giai"] or ("Ván máy đấu máy" if v["may"] else None), v["kq"], v.get("ghi_chu"); g = json.loads(s.tep.read_text("utf-8")) if s.tep.suffix == ".json" else {}; s.tam_giu = g.get("tam_giu"); s.loai = g.get("loai") if s.tep.parent.parent.name == "the" else None          # "the", "bay" hoặc None là ván thật
        b = pp.ban_dau(v); so = 0; dau = {}
        for o, (ma_, ben) in sorted(ban_trong_tai(b).items(), key=lambda k: (k[0][1], k[0][0])): dau[o] = Quan(so, ma_, ben); so += 1
        s.the, s.nuoc, s.fen, s.ly = [dau], [], [s._fen(b)], None
        for i, m in enumerate(v["nuoc"]):
            if m not in b.hop_le(): raise SaiLuat(f"{s.id}, nước {i + 1}: {m} không đúng luật")
            s._di(b, i + 1, m)
        kq = None if getattr(b.v, "duoc_xin_hoa", False) and s.kq in ("1-0", "0-1") else b.ket_qua          # thế lặp mà không ai xin hòa thì theo kết quả thật
        if kq and s.kq not in ("*", kq[0]): raise SaiLuat(f"{s.id}: kỳ phổ ghi {s.kq}, thế cuối là {kq[0]}")
        if kq: s.kq, s.ly = kq

    @staticmethod
    def _fen(b): return b.v.fen() if b.mon != "co-up" else b.the()

    def _di(s, b, stt, m):
        t0 = s.the[-1]; a, z = (o_so(x, s.mon) for x in b.tu_den(m)); q = t0[a]; ten = b.ten(m); e = b.di(m); t1 = dict(t0); del t1[a]
        n = Nuoc(stt, q.ben, m, ten, a, z, q)
        if z in t0: n.bat, n.o_bat = t0[z], z
        moi = q
        if s.mon == "co-up" and q.ma == "X": moi = replace(q, ma=e["ma_lat"]); n.lat, n.xs = e["ma_lat"], e["xs"]
        if s.mon == "co-vua":
            if q.ma == "P" and a[0] != z[0] and z not in t0: o = (z[0], a[1]); n.bat, n.o_bat = t1.pop(o), o; n.dac_biet.append("qua-duong")
            if q.ma == "P" and z[1] in (0, 7): moi = replace(q, ma=m[-1].upper()); n.phong = moi.ma; n.dac_biet.append("phong-cap")
            if q.ma == "K" and abs(a[0] - z[0]) == 2:
                x0, x1 = ((7, a[1]), (5, a[1])) if z[0] > a[0] else ((0, a[1]), (3, a[1])); t1[x1] = t1.pop(x0); n.xe = (t1[x1].so, x0, x1); n.dac_biet.append("nhap-thanh")
        t1[z] = moi; that = ban_trong_tai(b)
        if {o: (p.ma, p.ben) for o, p in t1.items()} != that: raise LoiStudio("thế cờ", f"{s.id}, nước {stt} {m}: bàn dựng hình lệch bàn trọng tài")
        n.chieu = b.bi_chieu(); n.het = bool(b.ket_qua and b.ket_qua[1] == "chiếu bí"); s.the.append(t1); s.nuoc.append(n); s.fen.append(s._fen(b))

    def bat_duoc(s, i, ben):
        """Những quân bên 'ben' đã bắt tới nước i. Quân bắt lúc còn úp vẫn là 'X': người xem không được biết nó là gì."""
        return [n.bat for n in s.nuoc[:i] if n.bat and n.ben == ben]

    def toi_luot(s, i):
        """Bên tới lượt tại thế i. Thế dựng sẵn có thể bắt đầu từ bên đi sau, nên không suy từ số chẵn lẻ."""
        if i < len(s.nuoc): return s.nuoc[i].ben
        return 1 - s.nuoc[-1].ben if s.nuoc else int(s.mon != "co-up" and s.fen[0].split()[1] == "b")

    def o_tuong(s, i, ben): return next(o for o, q in s.the[i].items() if q.ma == "K" and q.ben == ben)

    def cong_khai(s):
        """Nội dung moves.json: chỉ gồm điều khán giả được thấy."""
        ten = lambda o: None if o is None else o_ten(o, s.mon); ra = []
        for n in s.nuoc:
            d = asdict(n); d |= {"tu": ten(n.tu), "den": ten(n.den), "o_bat": ten(n.o_bat), "quan": n.quan.ma, "bat": n.bat and n.bat.ma, "xe": n.xe and [ten(n.xe[1]), ten(n.xe[2])]}
            ra.append({k: v for k, v in d.items() if v not in (None, [], False)})
        return {"v": "moves-1", "mon": s.mon, "id": s.id, "ben": s.ben, "giai": s.giai, "kq": s.kq, "ly": s.ly, "the_dau": s.fen[0], "nuoc": ra}


def di_bien(van, i, cac, day_du=True):
    """Đi thử một biến từ thế i của ván, trả [(Nuoc, thế sau)]. Dùng cho biến phân tích, không đụng tới ván thật.
    Cờ úp: gặp nước lật quân thì dừng ngay trước nước đó, vì lật ra gì chưa ai biết."""
    t, ra, fen = van.the[i], [], van.fen[i]; ben = van.toi_luot(i)
    for k, m in enumerate(cac):
        a, z = _tach(m, van.mon); q = t.get(a)
        if q is None or q.ben != ben: raise LoiStudio("biến phân tích", f"nước {m} không có quân để đi")
        if van.mon == "co-up":
            b = [U.VAI and "."] * 90
            for (c, h), p in t.items(): b[h * 9 + c] = p.ma.lower() if p.ben else p.ma
            if (a[1] * 9 + a[0], z[1] * 9 + z[0]) not in set(U.cac_nuoc(b, ben)): raise SaiLuat(f"biến {m} sai luật")
            if q.ma == "X": break
            ten = pp.ten_xq(b, m[:4], "NRCPAB"); b[z[1] * 9 + z[0]], b[a[1] * 9 + a[0]] = b[a[1] * 9 + a[0]], "."; chieu = U.bi_chieu(b, 1 - ben)
        else:
            import pyffish as sf
            bt = "xiangqi" if van.mon == "co-tuong" else "chess"
            if m not in sf.legal_moves(bt, fen, []): raise SaiLuat(f"biến {m} sai luật")
            ten = pp.BanFairy(van.mon, fen).ten(m, fen); fen = sf.get_fen(bt, fen, [m]); chieu = bool(sf.gives_check(bt, fen, []))
        t1 = dict(t); del t1[a]; n = Nuoc(i + k + 1, ben, m, ten, a, z, q, chieu=chieu)
        if z in t: n.bat, n.o_bat = t[z], z
        moi = q
        if van.mon == "co-vua":
            if q.ma == "P" and a[0] != z[0] and z not in t: o = (z[0], a[1]); n.bat, n.o_bat = t1.pop(o), o
            if q.ma == "P" and z[1] in (0, 7): moi = replace(q, ma=m[-1].upper()); n.phong = moi.ma
            if q.ma == "K" and abs(a[0] - z[0]) == 2: x0, x1 = ((7, a[1]), (5, a[1])) if z[0] > a[0] else ((0, a[1]), (3, a[1])); t1[x1] = t1.pop(x0); n.xe = (t1[x1].so, x0, x1)
        t1[z] = moi; ra.append((n, t1)); t, ben = t1, 1 - ben
    return ra


def _tach(m, mon): a = re.fullmatch(r"([a-i]\d+)([a-i]\d+)[a-z+]*", m); return o_so(a[1], mon), o_so(a[2], mon)


def tim(ma, mon=None):
    """Tìm kỳ phổ theo mã: 'AMS1889_LASBAU', 'TH02', 'UP504', hoặc 'bo-1:123' cho kho cờ úp nhiều ván."""
    if Path(ma).exists(): return Path(ma), None
    if ":" in ma:
        bo, so = ma.split(":")
        for f in sorted((GOC / "ky-pho/co-up" / bo).glob("*.jsonl.gz")):
            from dau_truong.ky_pho import doc_kho
            if any(str(v.get("id")) == so for v in doc_kho(f)): return f, so
    for f in sorted((GOC / "ky-pho").glob(f"**/{ma}.*")):
        if f.suffix in (".json", ".pgn", ".sgf") and (mon is None or f"/{mon}/" in str(f)): return f, None
    raise LoiStudio("kỳ phổ", f"không tìm thấy ván {ma}")
