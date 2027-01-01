"""Nhận đòn chiến thuật bằng luật cờ, không đoán. Mỗi đòn trả kèm các ô làm chứng để vẽ lên bàn, không đủ điều kiện thì không gọi tên.

nhan_don(van, i) xét nước thứ i. Điều kiện của từng đòn ghi ngay cạnh mã và trong docs/STUDIO.md."""
import phan_tich as pp
from dau_truong import co_up as U

from .van import o_so

TEN = {"chieu": "Chiếu", "chieu-doi": "Chiếu đôi", "chieu-mo": "Chiếu mở", "chieu-het": "Chiếu hết", "ghim": "Ghim quân", "xien": "Xiên quân", "don-doi": "Đòn đôi", "thi-quan": "Thí quân", "bay-khai-cuoc": "Bẫy khai cuộc",
       "nhap-thanh": "Nhập thành", "qua-duong": "Bắt Tốt qua đường", "phong-cap": "Phong cấp", "phao-dau": "Pháo đầu", "song-phao": "Song Pháo", "song-xe": "Song Xe", "ma-ngoa-tao": "Mã ngọa tào", "xe-phao": "Xe Pháo phối hợp",
       "thi-xe": "Thí Xe", "thi-phao": "Thí Pháo", "thi-ma": "Thí Mã", "sat-cuc": "Sát cục", "phan-sat": "Phản sát", "sai-lam": "Sai lầm", "xuat-sac": "Nước xuất sắc", "lat-manh": "Lật quân mạnh"}


def _ban_vua(van, i):
    import chess
    b = chess.Board(van.fen[i]); return b


def _ban90(the):
    b = ["."] * 90
    for (c, h), q in the.items(): b[h * 9 + c] = q.ma.lower() if q.ben else q.ma
    return b


_o = lambda x: (x % 9, x // 9)
_ov = lambda x: (x % 8, x // 8)


def tan_cong(van, i, o):
    """Các ô có quân địch mà quân ở ô o bắt được theo hình học, tại thế i."""
    q = van.the[i][o]
    if van.mon == "co-vua": b = _ban_vua(van, i); return [_ov(x) for x in b.attacks(o[1] * 8 + o[0]) if _ov(x) in van.the[i] and van.the[i][_ov(x)].ben != q.ben]
    return [_o(d) for d in U._dich(_ban90(van.the[i]), o[1] * 9 + o[0]) if _o(d) in van.the[i]]


def ai_bat(van, i, o, ben):
    """Các ô có quân của 'ben' đang nhắm ô o (kể cả nhắm để giữ quân nhà)."""
    if van.mon == "co-vua": b = _ban_vua(van, i); return [_ov(x) for x in b.attackers(ben == 0, o[1] * 8 + o[0])]
    b = _ban90(van.the[i]); d = o[1] * 9 + o[0]; b[d] = "p" if ben == 0 else "P"          # đặt quân giả phe kia để tính cả nước giữ
    return [_o(x) for x in range(90) if b[x] != "." and (b[x].isupper() == (ben == 0)) and x != d and d in U._dich(b, x)]


def chieu_tu(van, i):
    """Các ô có quân đang chiếu Tướng của bên sắp đi, tại thế i."""
    ben = van.nuoc[i - 1].ben; k = van.o_tuong(i, 1 - ben); return [o for o in ai_bat(van, i, k, ben) if van.the[i][o].ma != "K"]


def khong_giu(van, i, ben):
    """Quân của 'ben' đang bị nhắm mà không ai giữ, trừ Tướng."""
    return [o for o, q in van.the[i].items() if q.ben == ben and q.ma not in "KX" and ai_bat(van, i, o, 1 - ben) and not ai_bat(van, i, o, ben)]


def _gia(van, q): return pp.GIA[van.mon].get(q.ma, 0)


def _tia_vua(o, huong, cot=8, hang=8):
    c, h = o
    while 0 <= (c := c + huong[0]) < cot and 0 <= (h := h + huong[1]) < hang: yield c, h


def nhan_don(van, i, pt=None):
    """Danh sách đòn của nước i: [{'don', 'ten', 'o': ô làm chứng, 'tu': quân ra đòn}]."""
    n = van.nuoc[i - 1]; t, t0 = van.the[i], van.the[i - 1]; dich = 1 - n.ben; ra = []; z = n.den; x = pt["nuoc"][i - 1] if pt else {}; nhan = x.get("nhan", [])
    them = lambda don, *o, tu=z: ra.append({"don": don, "ten": TEN[don], "o": [p for p in o if p], "tu": tu})
    k = van.o_tuong(i, dich) if any(q.ma == "K" and q.ben == dich for q in t.values()) else None; ch = chieu_tu(van, i) if n.chieu or n.het else []
    if n.het: them("chieu-het", k, *ch)
    elif n.chieu: them("chieu", k, *ch)
    if len(ch) >= 2: them("chieu-doi", k, *ch)
    if ch and z not in ch and not (n.xe and n.xe[2] in ch): them("chieu-mo", k, *ch, tu=ch[0])          # quân chiếu không phải quân vừa đi: đường mở ra sau lưng nó
    ra += [{"don": d, "ten": TEN[d], "o": [z], "tu": n.tu} for d in n.dac_biet]
    if van.mon == "co-vua": _vua(van, i, them)
    else: _tuong(van, i, them, ch, k)
    if "thi" in nhan and x.get("mat") == "quân úp": nhan = [k for k in nhan if k != "thi"]          # cờ úp: mất một quân chưa ai biết là gì thì không dám gọi là thí
    if "thi" in nhan:
        them("thi-quan", z)
        if van.mon != "co-vua" and x.get("mat") in ("Xe", "Pháo", "Mã"): them({"Xe": "thi-xe", "Pháo": "thi-phao", "Mã": "thi-ma"}[x["mat"]], z)
    if "sai" in nhan or "ngoat" in nhan and (x.get("p1") or 0) < (x.get("p0") or 0) - .12 and x.get("tot") != n.m: them("sai-lam", z)
    if "thi" in nhan and x.get("tot") == n.m and (x.get("p1") or 0) >= .55: them("xuat-sac", z)          # xuất sắc: thí quân, đúng nước engine chọn, mà vẫn trên cơ
    if "lat-manh" in nhan: them("lat-manh", z)
    if x.get("het_trong") and x["het_trong"] > 0 and x.get("tot") == n.m: ra.append({"don": "sat-cuc", "ten": TEN["sat-cuc"], "o": [k], "tu": z, "trong": x["het_trong"]})       # engine đã tính ra chiếu hết từ thế trước nước này
    if pt and i <= 24 and i >= 2 and "sai" in pt["nuoc"][i - 2].get("nhan", []) and x.get("tot") == n.m and pt["nuoc"][i - 2]["p0"] - pt["nuoc"][i - 2]["p1"] >= .25: them("bay-khai-cuoc", van.nuoc[i - 2].den)
    if n.het and _dich_sap_het(van, i): them("phan-sat", k)
    return list({d["don"]: d for d in reversed(ra)}.values())[::-1]


def _vua(van, i, them):
    import chess
    n = van.nuoc[i - 1]; t = van.the[i]; b = _ban_vua(van, i); z = n.den; q = t[z]; dich = 1 - n.ben; mau = dich == 0
    b0 = _ban_vua(van, i - 1)
    for o, p in t.items():                                   # ghim: quân địch vừa bị ghim cứng vào Vua, trước nước này thì chưa
        s = o[1] * 8 + o[0]
        if p.ben == dich and p.ma != "K" and b.is_pinned(mau, s) and not (t.get(o) == van.the[i - 1].get(o) and b0.is_pinned(mau, s)):
            tia = [_ov(y) for y in b.pin(mau, s)]; g = next((y for y in tia if y in t and t[y].ben == n.ben), None)
            if g: them("ghim", o, van.o_tuong(i, dich), tu=g)
    if q.ma in "BRQ":                                        # xiên: quân xa nhắm quân quý đứng trước, sau lưng nó cùng đường là quân kém hơn và không ai giữ
        for hu in [(1, 0), (-1, 0), (0, 1), (0, -1)] * (q.ma in "RQ") + [(1, 1), (1, -1), (-1, 1), (-1, -1)] * (q.ma in "BQ"):
            gap = [o for o in _tia_vua(z, hu) if o in t][:2]
            if len(gap) == 2 and all(t[o].ben == dich for o in gap) and t[gap[1]].ma != "K" and _gia(van, t[gap[0]]) > _gia(van, t[gap[1]]) and _gia(van, t[gap[0]]) > _gia(van, q) and _gia(van, t[gap[1]]) >= 3: them("xien", *gap)
    _doi(van, i, them)


def _doi(van, i, them):
    """Đòn đôi: quân vừa đi nhắm cùng lúc từ hai quân địch trở lên, mỗi quân hoặc là Tướng, hoặc quý hơn nó, hoặc không ai giữ; và nó không bị bắt có lời."""
    n = van.nuoc[i - 1]; t = van.the[i]; z = n.den; q = t[z]; dich = 1 - n.ben
    if q.ma in "KX" or n.het: return
    dich_nham = [o for o in tan_cong(van, i, z) if t[o].ma == "K" or t[o].ma != "X" and _gia(van, t[o]) >= 2 and (_gia(van, t[o]) > _gia(van, q) + .9 or not ai_bat(van, i, o, dich))]
    if len(dich_nham) < 2: return
    bat_lai = ai_bat(van, i, z, dich); giu = ai_bat(van, i, z, n.ben)
    if bat_lai and (not giu or min(_gia(van, t[o]) for o in bat_lai) < _gia(van, q)): return
    them("don-doi", *dich_nham)


def _tuong(van, i, them, ch, k):
    n = van.nuoc[i - 1]; t = van.the[i]; z = n.den; q = t[z]; ta = n.ben; quan = lambda ma: [o for o, p in t.items() if p.ma == ma and p.ben == ta]
    if van.mon == "co-tuong" and i <= 10 and q.ma == "C" and z[0] == 4 and n.tu[1] == z[1]: them("phao-dau", z)                                           # Pháo vào lộ giữa trong 5 hiệp đầu
    if not k: _doi(van, i, them); return
    phao, xe = quan("C"), quan("R")
    for c in ch:
        if t[c].ma == "C":                                   # Song Pháo: Pháo chiếu dùng chính Pháo nhà làm ngòi
            giua = _giua(c, k); ngoi = [o for o in giua if o in t]
            if len(ngoi) == 1 and ngoi[0] in phao: them("song-phao", c, ngoi[0], k)
        if t[c].ma == "R" and any(o != c and _ap(van, i, o, k) for o in xe): them("song-xe", *xe, k)          # Song Xe: một Xe chiếu, Xe kia khóa hàng hoặc cột sát Tướng
        if t[c].ma == "N" and c == ((c[0], 8) if ta == 0 else (c[0], 1)) and c[0] in (2, 6) and k == ((4, 9) if ta == 0 else (4, 0)): them("ma-ngoa-tao", c, k)       # Mã ngọa tào: Mã ở chân Tượng địch, chiếu Tướng tại gốc
        if t[c].ma in "RC" and any(t[o].ma != t[c].ma and (o[0] == k[0] or o[1] == k[1] or _ap(van, i, o, k)) for o in phao + xe if o != c): them("xe-phao", c, *[o for o in phao + xe if t[o].ma != t[c].ma][:1], k)
    _doi(van, i, them)


def _giua(a, b):
    dc, dh = (b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1]); c, h = a[0] + dc, a[1] + dh; ra = []
    while (c, h) != b: ra.append((c, h)); c, h = c + dc, h + dh
    return ra


def _ap(van, i, o, k):
    """Xe hoặc Pháo ở ô o có kiểm soát ô nào sát Tướng k không."""
    b = _ban90(van.the[i]); q = van.the[i][o]
    for dc, dh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d = (k[0] + dc, k[1] + dh)
        if not (3 <= d[0] <= 5 and 0 <= d[1] <= 9) or d == o: continue
        c = b[:]; y = d[1] * 9 + d[0]
        if c[y] == "." or c[y].isupper() == (q.ben == 1):
            c[y] = "p" if q.ben == 0 else "P"
            if y in U._dich(c, o[1] * 9 + o[0]): return True
    return False


def _dich_sap_het(van, i):
    """Phản sát: nếu nước chiếu hết này chậm một nhịp thì chính đối phương có nước chiếu hết ngay."""
    n = van.nuoc[i - 1]; dich = 1 - n.ben
    if van.mon == "co-vua":
        b = _ban_vua(van, i - 1)
        if b.is_check(): return False
        b.push(__import__("chess").Move.null())
        for m in list(b.legal_moves):
            b.push(m); het = b.is_checkmate(); b.pop()
            if het: return True
        return False
    b = _ban90(van.the[i - 1])
    if U.bi_chieu(b, n.ben): return False
    for a, z in list(U.cac_nuoc(b, dich)):
        if b[a] in "Xx": continue
        c = b[:]; c[z], c[a] = c[a], "."
        if U.bi_chieu(c, n.ben) and next(U.cac_nuoc(c, n.ben), None) is None: return True
    return False
