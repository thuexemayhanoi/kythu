#!/usr/bin/env python3
"""Đọc kỳ phổ, đi lại từng nước theo luật, hỏi engine nếu có, rồi ghi ra phan-tich.json: chỉ gồm dữ kiện kiểm được, chưa có lời văn.

  python3 phan_tich.py van.json -o ra/phan-tich.json --may jqe --nut 200000
  python3 phan_tich.py van.pgn --mon co-vua --may "/duong/dan/stockfish" -o ra/phan-tich.json

Đọc được: JSON hoặc JSONL.gz của kythu (cờ úp, thêm --id), JSON cờ tướng của kythu và cotuong-clip, PGN cờ vua, SGF cờ vây,
và JSON chung {"mon", "ben": [tên, tên], "nuoc": [...], "kq"} cho co-tuong, co-vua, shogi, janggi, othello, co-vay."""
import argparse
import json
import math
import re
import sys
from pathlib import Path

DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(next((p for p in DAY.parents if (p / "dau_truong/co_up.py").exists()), DAY / "luat")))      # trong kythu thì dùng thẳng, mang đi nơi khác thì dùng bản kèm theo
from dau_truong import co_up as U  # noqa: E402
from dau_truong.dong_co import DS, DongCo  # noqa: E402
from dau_truong.tro_choi import SaiLuat, tao  # noqa: E402

PHE = {"co-tuong": ("Đỏ", "Đen"), "co-up": ("Đỏ", "Đen"), "co-vua": ("Trắng", "Đen"), "shogi": ("Đen", "Trắng"), "janggi": ("Sở", "Hán"), "othello": ("Đen", "Trắng"), "co-vay": ("Đen", "Trắng")}
XQ = dict(K="Tướng", A="Sĩ", B="Tượng", N="Mã", R="Xe", C="Pháo", P="Tốt")
QUAN = {"co-tuong": XQ, "co-up": XQ, "janggi": XQ, "co-vua": dict(K="Vua", Q="Hậu", R="Xe", B="Tượng", N="Mã", P="Tốt"),
        "shogi": {"K": "Vua", "R": "Phi Xa", "B": "Giác Hành", "G": "Kim Tướng", "S": "Ngân Tướng", "N": "Quế Mã", "L": "Hương Xa", "P": "Tốt", "+R": "Long Vương", "+B": "Long Mã", "+S": "Thành Ngân", "+N": "Thành Quế", "+L": "Thành Hương", "+P": "Tốt thành Kim"}, "othello": {"P": "quân"}, "co-vay": {"P": "quân"}}
GIA = {"co-tuong": dict(R=9, C=4.5, N=4, A=2, B=2, P=1, K=99), "co-up": dict(R=9, C=4.5, N=4, A=2.2, B=2.5, P=1.2, X=3.3, K=99), "janggi": dict(R=13, C=7, N=5, B=3, A=3, P=2, K=99), "co-vua": dict(Q=9, R=5, B=3, N=3, P=1, K=99),
       "shogi": {"R": 10, "B": 8, "G": 6, "S": 5, "N": 4, "L": 3, "P": 1, "+R": 12, "+B": 10, "+S": 6, "+N": 6, "+L": 6, "+P": 7, "K": 99}, "othello": {"P": 0}, "co-vay": {"P": 0}}
BIEN = "abcdefghijklmnop"


def ten_xq(b, m, ngua="NRCP"):
    """Tên nước kiểu Việt Nam trên bàn 90 ô: 'Pháo 2 bình 5', 'Xe trước tiến 3'. Quân úp gọi theo ô nó đứng: 'Pháo úp 2 bình 5'."""
    o, d = U.so_o(m[:2]), U.so_o(m[2:4]); p = b[o]; do = p.isupper(); lo = lambda c: 9 - c if do else c + 1; v = U.VAI[o] if p in "Xx" else p.upper()
    cung = sorted((x for x in range(o % 9, 90, 9) if b[x] == p), reverse=do) if p not in "Xx" and v in ngua else [o]; k = cung.index(o)
    ten = XQ[v] + (" úp" if p in "Xx" else "") + (f" {lo(o % 9)}" if len(cung) == 1 else " trước" if k == 0 else " sau" if k == len(cung) - 1 else " giữa" if len(cung) == 3 else f" thứ {k + 1}")
    buoc = (d // 9 - o // 9) * (1 if do else -1)
    return f"{ten} bình {lo(d % 9)}" if not buoc else f"{ten} {'tiến' if buoc > 0 else 'thoái'} {lo(d % 9) if v in 'NAB' else abs(buoc)}"


def quanh_tuong(o_quan, ben, quan, ke, ngoi_o=None):
    """Quân nhà đứng sát Tướng của bên 'ben', và quân nhà đang làm ngòi cho Pháo địch. o_quan: {ô: quân}, ke(ô) trả các ô liền kề."""
    phe = str.isupper if ben == 0 else str.islower; t = next((o for o, p in o_quan.items() if p.upper() == "K" and phe(p)), None); la = lambda o: o in o_quan and phe(o_quan[o].strip("+"))
    r = {"nha": [quan(o_quan[o]) for o in ke(t) if la(o)] if t is not None else []}
    if ngoi_o is not None and la(ngoi_o): r["ngoi"] = quan(o_quan[ngoi_o])
    return r


def ngoi_phao(b, d, ben):
    """Bàn 90 ô: Pháo ở ô d đang chiếu Tướng bên 'ben' thì trả ô làm ngòi."""
    k = b.index("K" if ben == 0 else "k")
    if b[d].upper() != "C" or (d % 9 != k % 9 and d // 9 != k // 9): return None
    s = (9 if d // 9 != k // 9 else 1) * (1 if k > d else -1); giua = [o for o in range(d + s, k, s) if b[o] != "."]; return giua[0] if len(giua) == 1 else None


class BanUp:
    """Cờ úp, dùng thẳng trọng tài của kho."""
    mon = "co-up"
    def __init__(s, bg): s.v = U.CoUp(hat=int(bg["hat"]), luat=bg["luat"]) if bg.get("hat") is not None else U.CoUp(xep=bg["xep"], luat=bg.get("luat", "viet-nam"), dau=bg.get("dau", 0))
    ben = property(lambda s: s.v.ben)
    ket_qua = property(lambda s: s.v.ket_qua)
    def hop_le(s): return s.v.nuoc_hop_le()
    def bi_chieu(s): return U.bi_chieu(s.v.b, s.v.ben)
    def o(s, x): return s.v.b[U.so_o(x)]
    def tu_den(s, m): return m[:2], m[2:4]
    def ten(s, m): return ten_xq(s.v.b, m, "NRCPAB")
    def dem(s): return [sum(p.isupper() for p in s.v.b), sum(p.islower() for p in s.v.b)]
    def quan(s, p): return "quân úp" if p in "Xx" else XQ[p.upper()]

    def di(s, m):
        t = {"quan": XQ[U.vai(s.v.b, U.so_o(m[:2]))] + (" úp" if s.o(m[:2]) in "Xx" else "")}; k = s.v.di(m)
        return t | {"bat": XQ.get(k["b"]), "bat_up": k["bu"], "lat": XQ.get(k["l"]), "xs": round(k["x"] * 100) if k["x"] else None, "ma_lat": k["l"], "ma_bat": "X" if k["bu"] else k["b"]}

    def doa(s, m):
        """Quân đối phương vừa bị quân này ngắm mà bắt được có lời."""
        b, ben, d = s.v.b, 1 - s.v.ben, U.so_o(m[2:4]); ra = []
        for t in U._dich(b, d):
            q = b[t]
            if q in ".Kk" or not U._an_toan(b, d, t, ben): continue
            c = b[:]; c[t], c[d] = c[d], "."; lai = any(y == t for _, y in U.cac_nuoc(c, 1 - ben)); g = GIA[s.mon]
            if not lai or g[q.upper()] > g[b[d].upper()] + 1: ra.append((g[q.upper()], s.quan(q)))
        return max(ra)[1] if ra else None

    def sat_tuong(s, m): b, ben = s.v.b, s.v.ben; return quanh_tuong({o: p for o, p in enumerate(b) if p != "."}, ben, s.quan, lambda o: [t[0] for t in U.TIA[o] if t and t[0] in U.CUNG], ngoi_phao(b, U.so_o(m[2:4]), ben))
    def the(s): return s.v.fen(s.v.ben).split()[0]

    def bien(s, cac):
        b, ra = s.v.b[:], []
        for m in cac[:3]:
            o, d = U.so_o(m[:2]), U.so_o(m[2:4])
            if b[o] == ".": break
            ra.append(ten_xq(b, m[:4], "NRCPAB")); up = b[o] in "Xx"; b[d], b[o] = b[o], "."
            if up: break                                  # lật ra gì thì chưa ai biết, nên không kể tiếp
        return ra

    def vi_tri(s, dem): return s.v.vi_tri(s.v.ben, dem)
    def doc(s, m): return m[:4]
    def be(s, ben):
        up = [i for i in range(90) if s.v.b[i] == "Xx"[ben]]; return {"up": len(up), "xe": round(100 * s.v.xac_suat(1 - ben, up[0]).get("R", 0)) if up else 0}


class BanFairy:
    """Cờ tướng, cờ vua, Shogi, Janggi, Othello qua Fairy-Stockfish."""
    def __init__(s, mon, fen=None): s.mon, s.v = mon, tao(mon, **({"fen": fen} if fen else {}))
    ben = property(lambda s: s.v.ben)
    ket_qua = property(lambda s: s.v.ket_qua)
    def hop_le(s): return s.v.nuoc_hop_le()

    def bi_chieu(s):
        import pyffish as sf
        return bool(sf.gives_check(s.v.bt, s.v.fen0, s.v.nuoc))

    @staticmethod
    def doc_ban(fen):
        hang = fen.split()[0].split("[")[0].split("/"); b = {}
        for y, h in enumerate(hang):
            x = 0
            for so, q in re.findall(r"(\d+)|(\+?[A-Za-z]~?)", h):
                if so: x += int(so)
                else: b[BIEN[x] + str(len(hang) - y)] = q.strip("~"); x += 1
        return b

    def tu_den(s, m):
        if "@" in m: return None, m.split("@")[1]
        a = re.fullmatch(r"([a-p]\d+)([a-p]\d+)[+a-z]*", m); return a[1], a[2]

    def quan(s, p): return QUAN[s.mon][p.upper()]
    def dem(s): b = s.doc_ban(s.v.fen()).values(); return [sum(p.strip("+").isupper() for p in b), sum(p.strip("+").islower() for p in b)]

    def ten(s, m, fen=None):
        fen = fen or s.v.fen(); b = s.doc_ban(fen); a, z = s.tu_den(m)
        if s.mon == "co-tuong":
            c = ["."] * 90
            for o, p in b.items(): c[BIEN.index(o[0]) + 9 * (int(o[1:]) - 1)] = p
            return ten_xq(c, a[0] + str(int(a[1:]) - 1) + z[0] + str(int(z[1:]) - 1))
        if s.mon == "co-vua": return ten_vua(fen, m)
        if s.mon == "othello": return "bỏ lượt" if a else f"nước {z}"
        if a is None: return f"thả {QUAN[s.mon][m[0]]} xuống {z}"
        if a == z: return "đứng yên một nhịp"
        return f"{s.quan(b[a])} từ {a} tới {z}" + (", phong cấp" if m.endswith("+") else "")

    def di(s, m):
        t0 = s.doc_ban(s.v.fen()); a, z = s.tu_den(m); q = t0.get(a) if a else m[0]; bat = t0.get(z) if a != z else None
        if s.mon == "co-vua" and q.upper() == "P" and a[0] != z[0] and not bat: bat = "P"          # bắt Tốt qua đường
        s.v.di(m); r = {"quan": "quân" if s.mon == "othello" else s.quan(q), "bat": s.quan(bat) if bat else None, "ma_bat": bat.upper() if bat else None}
        if s.mon == "othello": t1 = s.doc_ban(s.v.fen()); r["lat_mau"] = sum(o in t1 and t1[o] != p for o, p in t0.items())
        return r

    def _dao(s):
        f = s.v.fen().split(); f[1] = "b" if f[1] == "w" else "w"
        if s.mon == "co-vua": f[3] = "-"
        return " ".join(f)

    def doa(s, m):
        if s.mon in ("othello", "co-vay") or s.bi_chieu(): return None
        import pyffish as sf
        f, z, g, ra = s._dao(), s.tu_den(m)[1], GIA[s.mon], []; b = s.doc_ban(f)
        for x in sf.legal_moves(s.v.bt, f, []):
            a, t = s.tu_den(x)
            if a != z or t not in b or b[t].strip("+").isupper() == b[z].strip("+").isupper(): continue
            lai = any(s.tu_den(y)[1] == t for y in sf.legal_moves(s.v.bt, f, [x]))
            if not lai or g[b[t].upper()] > g[b[z].upper()] + .9: ra.append((g[b[t].upper()], s.quan(b[t])))
        return max(ra)[1] if ra else None

    def sat_tuong(s, m):
        if s.mon == "othello": return {}
        b, ben = s.doc_ban(s.v.fen()), s.v.ben; ke4 = s.mon in ("co-tuong",); d = None
        def ke(o): c, h = BIEN.index(o[0]), int(o[1:]); return [BIEN[c + x] + str(h + y) for x in (-1, 0, 1) for y in (-1, 0, 1) if (x or y) and not (ke4 and x and y) and c + x >= 0 and h + y > 0 and not (ke4 and (not 3 <= c + x <= 5 or 3 < h + y < 8))]
        if s.mon == "co-tuong":
            c = ["."] * 90
            for o, p in b.items(): c[BIEN.index(o[0]) + 9 * (int(o[1:]) - 1)] = p
            z = s.tu_den(m)[1]; d = ngoi_phao(c, BIEN.index(z[0]) + 9 * (int(z[1:]) - 1), ben); d = None if d is None else BIEN[d % 9] + str(d // 9 + 1)
        return quanh_tuong(b, ben, s.quan, ke, d)
    def the(s): return s.v.fen()

    def bien(s, cac):
        import pyffish as sf
        ra, f = [], s.v.fen()
        for m in cac[:3]:
            if m not in sf.legal_moves(s.v.bt, f, []): break
            ra.append(s.ten(m, f)); f = sf.get_fen(s.v.bt, f, [m])
        return ra

    def vi_tri(s, dem): return s.v.vi_tri(0)
    def doc(s, m): return m
    def be(s, ben): return None


class BanVay:
    """Cờ vây: chỉ đi quân và đếm quân bị bắt. Điểm số phải lấy từ file phân tích có sẵn (KataGo), kho này không kèm engine cờ vây."""
    mon, ket_qua = "co-vay", None
    def __init__(s, co=19): s.n, s.b, s.ben, s.ko, s.bat = co, {}, 0, None, [0, 0]
    def hop_le(s): return []
    def bi_chieu(s): return False
    def tu_den(s, m): return None, m
    def ten(s, m): return "bỏ lượt" if m == "pass" else f"nước {m}"
    def dem(s): return [sum(v == c for v in s.b.values()) for c in (0, 1)]
    def quan(s, p): return "quân"
    def _ke(s, o): c, h = BIEN2.index(o[0]), int(o[1:]); return [BIEN2[x] + str(y) for x, y in ((c + 1, h), (c - 1, h), (c, h + 1), (c, h - 1)) if 0 <= x < s.n and 1 <= y <= s.n]

    def nhom(s, o):
        mau, da, khi, ngan = s.b[o], {o}, set(), [o]
        while ngan:
            for k in s._ke(ngan.pop()):
                if k not in s.b: khi.add(k)
                elif s.b[k] == mau and k not in da: da.add(k); ngan.append(k)
        return da, khi

    def di(s, m):
        ben, chet = s.ben, set()
        if m != "pass":
            if m in s.b or m == s.ko or not re.fullmatch(r"[A-HJ-T]\d+", m): raise SaiLuat(f"không đặt được ở {m}")
            s.b[m] = ben
            for k in s._ke(m):
                if s.b.get(k) == 1 - ben and k not in chet:
                    da, khi = s.nhom(k)
                    if not khi: chet |= da
            for k in chet: del s.b[k]
            da, khi = s.nhom(m)
            if not khi: del s.b[m]; raise SaiLuat(f"tự hết khí ở {m}")
            s.ko = next(iter(chet)) if len(chet) == len(da) == len(khi) == 1 else None; s.bat[ben] += len(chet)
        s.ben = 1 - ben; return {"quan": "quân", "bat": ("một quân" if len(chet) == 1 else f"{len(chet)} quân") if chet else None, "so_bat": len(chet), "ma_bat": "P" if chet else None}

    def doa(s, m):
        if m == "pass": return None
        for k in s._ke(m):
            if s.b.get(k) == s.ben:
                da, khi = s.nhom(k)
                if len(khi) == 1: return f"nhóm {len(da)} quân sắp hết khí" if len(da) > 1 else "một quân sắp hết khí"
        return None
    def sat_tuong(s, m): return {}
    def the(s): return None
    def bien(s, cac): return [s.ten(m) for m in cac[:3]]
    def be(s, ben): return None


BIEN2 = "ABCDEFGHJKLMNOPQRST"


def ten_vua(fen, m):
    import chess
    b = chess.Board(fen); x = chess.Move.from_uci(m); k = b.piece_at(x.from_square).symbol().upper(); q = QUAN["co-vua"][k]
    if b.is_castling(x): return "nhập thành " + ("gần" if b.is_kingside_castling(x) else "xa")
    cung = [y for y in b.legal_moves if y.to_square == x.to_square and y.from_square != x.from_square and b.piece_type_at(y.from_square) == b.piece_type_at(x.from_square)]
    return q + (f" {chess.square_name(x.from_square)}" if cung else "") + (" bắt " if b.is_capture(x) else " ") + chess.square_name(x.to_square) + (f" phong {QUAN['co-vua'][chess.piece_symbol(x.promotion).upper()]}" if x.promotion else "")


# --- đọc kỳ phổ ---
def doc(tep, mon=None, ma=None):
    """Trả {'mon', 'id', 'ben', 'may', 'giai', 'kq', 'nuoc', 'goc', 'diem'}; nuoc theo cách viết của engine."""
    t = Path(tep); r = {"id": ma or t.stem, "ben": None, "may": None, "giai": None, "kq": "*", "ly": None, "goc": {}, "diem": None}
    if ".jsonl" in t.name:
        from dau_truong.ky_pho import doc_kho
        bg = next((v for v in doc_kho(t) if ma is None or str(v.get("id")) == str(ma)), None) or sys.exit(f"không thấy ván {ma}"); return _tu_up(bg, r | {"id": f"{bg.get('bo', 'van')}-{bg.get('id')}"})
    s = t.read_text("utf-8-sig")
    if t.suffix == ".sgf": return r | _sgf(s) | {"mon": "co-vay"}
    if t.suffix == ".pgn" and '[Variant "Jieqi"]' in s:
        from dau_truong.ky_pho import doc_pgn
        return _tu_up(doc_pgn(s), r)
    if t.suffix == ".pgn":
        import io

        import chess.pgn
        g = chess.pgn.read_game(io.StringIO(s)); h = g.headers
        return r | {"mon": "co-vua", "ben": [h.get("White", "Trắng"), h.get("Black", "Đen")], "giai": h.get("Event"), "kq": h.get("Result", "*"), "nuoc": [m.uci() for m in g.mainline_moves()], "goc": {"fen": h["FEN"]} if "FEN" in h else {}}
    d = json.loads(s); d = d.get("games", [d])[0] if ma is None or "games" not in d else next(g for g in d["games"] if g["id"] == ma)
    if d.get("mon") == "co-up": return _tu_up(d, r | {"id": str(d.get("id", t.stem))})
    if "moves" in d and "red" in d:          # cờ tướng của cotuong-clip và kythu/ky-pho/co-tuong
        nam = f", năm {d['year']}" if d.get("year") and str(d["year"]) not in (d.get("event") or "") else ""
        return r | {"mon": "co-tuong", "id": d.get("id", t.stem), "ben": [d["red"]["name"], d["black"]["name"]], "giai": (d.get("event") or "") + nam, "kq": d["result"], "nuoc": [_len(m) for m in d["moves"]], "ghi_chu": d.get("status")}
    m = d["mon"]; return r | {"mon": m, "ben": d.get("ben"), "giai": d.get("giai"), "kq": d.get("kq", "*"), "nuoc": [_len(x) for x in d["nuoc"]] if m == "co-tuong" and d.get("iccs") else d["nuoc"], "goc": {"fen": d["fen"]} if d.get("fen") else {}, "diem": d.get("diem"), "id": str(d.get("id", t.stem))}


_len = lambda m: re.sub(r"([a-i])(\d)", lambda t: t[1] + str(int(t[2]) + 1), m)      # ICCS hàng 0-9 thành hàng 1-10
def _tu_up(bg, r): return r | {"mon": "co-up", **({"ben": [bg["do"], bg["den"]], "ghi_chu": bg.get("ghi_chu")} if bg.get("nguoi") else {"may": [bg["do"], bg["den"]]}), "giai": bg.get("giai"), "kq": bg["kq"], "ly": bg.get("ly"), "nuoc": [n["m"] for n in bg["nuoc"]], "goc": bg}


def _sgf(s):
    the = lambda k: (re.search(rf"(?<![A-Z]){k}\[([^\]]*)\]", s) or [0, None])[1]; co = int(the("SZ") or 19); ra = []
    for _, t in re.findall(r";\s*([BW])\[([a-t]{0,2})\]", s): ra.append("pass" if len(t) < 2 or t == "tt" else BIEN2[ord(t[0]) - 97] + str(co - ord(t[1]) + 97))
    kq = the("RE") or "*"; return {"ben": [the("PB") or "Đen", the("PW") or "Trắng"], "giai": the("EV"), "kq": "1-0" if kq[0] == "B" else "0-1" if kq[0] == "W" else "*", "ly": kq, "nuoc": ra, "goc": {"co": co}}


def ban_dau(v): return BanUp(v["goc"]) if v["mon"] == "co-up" else BanVay(v["goc"].get("co", 19)) if v["mon"] == "co-vay" else BanFairy(v["mon"], v["goc"].get("fen"))


# --- chấm điểm ---
def mo_may(may, mon, mang=None):
    """may: mã engine cờ úp trong engines.json, hoặc đường dẫn file chạy UCI bất kỳ. mang: file NNUE khi engine cần."""
    if not may: return None
    if may in DS: return DongCo(may, luong=1, bo_nho=128)
    if mon == "co-up": return DongCo(Path(may).stem, lenh=[str(Path(may).resolve())], tuy_chon={"EvalFile": str(Path(mang).resolve())} if mang else {}, bo_nho=128)
    tc = {"UCI_ShowWDL": "true"}
    if mon != "co-vua" or "fairy" in Path(may).name: tc |= {"UCI_Variant": {"co-tuong": "xiangqi", "co-vua": "chess", "othello": "flipello"}.get(mon, mon)}
    mang = mang or (next(Path(may).resolve().parent.glob("xiangqi-*.nnue"), None) if mon == "co-tuong" else None)
    return DongCo(Path(may).stem, lenh=[str(Path(may).resolve())], tuy_chon=tc | ({"EvalFile": str(Path(mang).resolve()), **({"Use NNUE": "true"} if "fairy" in Path(may).name else {})} if mang else {}), bo_nho=128)


def cua_thang(r, thang):
    if r["diem"] is None: return None
    if abs(r["diem"]) >= 29000: return float(r["diem"] > 0)
    if r["wdl"]: return (r["wdl"][0] + r["wdl"][1] / 2) / 1000
    return 1 / (1 + math.exp(-r["diem"] / thang))


def phan_tich(v, may=None, nut=200000, mang=None, e=None):
    """e: engine đã mở sẵn, hoặc vật có .nghi(), .dem, .thang như hội đồng engine cờ tướng của kythu. Bỏ trống thì mở theo may."""
    cho_muon = e is not None; b, n, e = ban_dau(v), [], e or mo_may(may, v["mon"], mang); tu_ghi = [x.get("p") for x in v["goc"].get("nuoc", [])] if v["mon"] == "co-up" else v["diem"] or []

    def cham(i):
        if b.ket_qua and not (getattr(b.v if hasattr(b, "v") else b, "duoc_xin_hoa", False) and i < len(v["nuoc"])): return {"wr": {"1-0": 1.0, "0-1": 0.0}.get(b.ket_qua[0], .5)}
        if e:
            r = e.nghi(b.vi_tri(e.dem), nut=nut); p = cua_thang(r, e.thang); m = b.doc(r["nuoc"])
            return {"wr": p if b.ben == 0 else None if p is None else 1 - p, "tot": m, "ten_tot": b.ten(m), "bien": b.bien([b.doc(x) for x in r["bien"]])}
        if i < len(tu_ghi) and tu_ghi[i] is not None: p = tu_ghi[i]; return {"wr": p if v["mon"] != "co-up" or b.ben == 0 else 1 - p}
        return {"wr": None}

    try:
        truoc = cham(0)
        for i, m in enumerate(v["nuoc"]):
            ben, chieu0, hl = b.ben, b.bi_chieu(), len(b.hop_le()); a, z = b.tu_den(m); x = {"stt": i + 1, "ben": ben, "m": m, "tu": a, "den": z, "ten": b.ten(m), "dang_bi_chieu": chieu0, "so_cach": hl}
            x |= b.di(m); sau = cham(i + 1); chieu = b.bi_chieu()
            x |= {"chieu": chieu, "het": bool(b.ket_qua and b.ket_qua[1] == "chiếu bí"), "hp": len(b.hop_le()), "doa": None if b.ket_qua or chieu else b.doa(m), "con": b.dem(), "wr0": truoc["wr"], "wr1": sau["wr"], "tot": truoc.get("tot"), "ten_tot": truoc.get("ten_tot"), "bien": truoc.get("bien"), "be": b.be(1 - ben), "the": b.the()}
            if chieu: x |= {k: y for k, y in b.sat_tuong(m).items() if y}
            n.append({k: y for k, y in x.items() if y is not None}); truoc = sau
    finally:
        if e and not cho_muon: e.dong()          # engine người gọi đưa vào thì người gọi tự đóng
    if getattr(getattr(b, "v", None), "duoc_xin_hoa", False) and v["kq"] in ("1-0", "0-1"): b.v.ket_qua = None                          # được xin hòa mà không xin: kết quả thật theo kỳ phổ
    kq, ly = b.ket_qua or (v["kq"], v["ly"]); ly = {"luật kết thúc ngay": "đếm quân" if v["mon"] == "othello" else None, "lặp thế hoặc quá số lượt": "lặp thế"}.get(ly, ly)
    if b.ket_qua and v["kq"] not in ("*", kq): raise SaiLuat(f"kỳ phổ ghi {v['kq']} nhưng thế cuối là {kq}")
    pt = {"v": "phan-tich-1", "mon": v["mon"], "id": v["id"], "phe": PHE[v["mon"]], "ben": v["ben"], "may_choi": v["may"], "giai": v["giai"], "ghi_chu": v.get("ghi_chu"), "kq": kq, "ly": ly if b.ket_qua else None,                      # ly rỗng: kỳ phổ dừng giữa chừng, không đoán lý do
           "may_cham": f"{may}, {nut} nút mỗi thế" if may else "điểm có sẵn đi kèm kỳ phổ" if any(x is not None for x in tu_ghi) else None, "nuoc": n}
    return nhan(pt)


# --- nhận biết sự kiện ---
def nhan(pt):
    """Gắn nhãn cho từng nước. Mỗi nhãn đều có điều kiện số liệu rõ ràng, ghi ở references/anh-xa.md."""
    n, g = pt["nuoc"], GIA[pt["mon"]]; N = len(n); doc_lap = bool(pt["may_cham"]) and "nút" in pt["may_cham"]
    luot_di, cuoi, chuoi = {}, 0, [0, 0]
    for x in n:                                                            # những con số đếm được từ chính ván cờ
        k = luot_di.pop((x["ben"], x.get("tu")), 0) + 1; luot_di[x["ben"], x["den"]] = k; x["ra_tay"] = k; chuoi[x["ben"]] = chuoi[x["ben"]] + 1 if x["chieu"] or x["het"] else 0; x["chuoi"] = chuoi[x["ben"]]
        if x.get("bat"): x["yen"] = x["stt"] - cuoi - 1; cuoi = x["stt"]
    wa = lambda i, k: None if n[i].get(k) is None else n[i][k] if n[i]["ben"] == 0 else 1 - n[i][k]            # cửa thắng của bên đi
    for i, x in enumerate(n):
        t = []; p0, p1 = wa(i, "wr0"), wa(i, "wr1"); d = None if p0 is None or p1 is None else p1 - p0; x["p0"], x["p1"] = p0, p1; gb = g.get(x.get("ma_bat") or "", 0)
        lay_lai = i + 1 < N and n[i + 1].get("bat") and n[i + 1]["den"] == x["den"]
        if x["het"]: t.append("het")
        if x.get("lat"): t.append("lat-manh" if x["ma_lat"] in "RCN" and x["xs"] <= 20 else "lat-yeu" if x["ma_lat"] in "ABP" else "lat")
        if x.get("bat"):
            if x.get("bat_up"): t.append("bat-up")
            elif lay_lai and not (i and n[i - 1].get("bat") and n[i - 1]["den"] == x["den"]): t.append("doi"); x["b2"] = n[i + 1]["bat"]
            else: t.append("bat-lon" if x.get("so_bat", 0) >= 4 else "bat")
        if x["chieu"] and not x["het"]: t.append("chieu")
        if x["dang_bi_chieu"] and x["so_cach"]: t.append("thoat")
        if x.get("doa"): t.append("doa")
        if d is not None and doc_lap and i + 1 < N:
            nguoc = n[i + 1]
            if not x.get("lat") and x.get("tot") and x["tot"] != x["m"] and d <= -.12: t.append("sai"); x["ten_dap"] = nguoc["ten"]        # cờ úp: nước lật quân có may rủi nên không kết tội
            if x.get("tot") == x["m"] and x["so_cach"] > 1 and not x.get("lat") and (x.get("bat") or x["chieu"] or x.get("doa")) and p1 >= .4: t.append("hay")
            if nguoc.get("bat") and i + 2 < N and not (n[i + 2].get("bat") and n[i + 2]["den"] == nguoc["den"]):                             # bỏ quân thật: bị bắt mà không bắt lại
                mat = g.get(nguoc.get("ma_bat") or "", 0) - gb
                if mat >= (1.9 if pt["mon"] == "co-vua" else 2.9) and not nguoc.get("lat") and p1 >= .45 and d >= -.06 and x.get("tot") == x["m"]:
                    t.append("thi"); x["mat"] = nguoc["bat"]; t[:] = [k for k in t if k != "doi"]
            if i and n[i - 1].get("bat") and "sai" in n[i - 1]["nhan"] and p0 - (1 - (n[i - 1]["p0"] or 0)) >= .15 and x.get("tot") == x["m"]: t.append("bay"); x["moi"] = n[i - 1]["bat"]
            if i and "sai" in n[i - 1]["nhan"] and n[i - 1]["p0"] >= .6 and p1 >= .5 and "bay" not in t: t.append("phan"); x["p_cu"] = 1 - n[i - 1]["p0"]
        if d is not None and not doc_lap and abs(d) >= .15 and not x.get("lat"): t.append("vot" if d > 0 else "sut")
        x["nhan"] = t
    co = [i for i in range(N) if n[i].get("wr1") is not None and n[i].get("wr0") is not None]
    if co:                                                                 # bước ngoặt: cú đổi cửa thắng lớn nhất mà sau đó cán cân ở hẳn bên kia
        lat = [(abs(n[i]["wr1"] - n[i]["wr0"]), i) for i in co if abs(n[i]["wr1"] - n[i]["wr0"]) >= .15 and all((n[j]["wr1"] > .5) == (n[i]["wr1"] > .5) for j in co if j > i) and (n[i]["wr0"] - .5) * (n[i]["wr1"] - .5) <= 0.02]
        if lat: n[max(lat)[1]]["nhan"].append("ngoat")
    for i, x in enumerate(n):
        d = abs((x.get("wr1") or .5) - (x.get("wr0") or .5)) if x.get("wr0") is not None and x.get("wr1") is not None else 0
        nang = {"het": 10, "ngoat": 9, "bay": 7, "thi": 8, "phan": 6, "sai": 4, "lat-manh": 5, "chieu": 2.5, "bat": 2, "doi": 1.8, "bat-up": 2.4, "hay": 1.8, "thoat": 1, "doa": 1.4, "lat": 1.2, "lat-yeu": .8, "bat-lon": 6, "vot": 6, "sut": 6}
        x["nang"] = round(.5 + sum(sorted((nang[k] for k in x["nhan"]), reverse=True)[:2]) + 5 * d + (g.get(x.get("ma_bat") or "", 0) / 4 if x.get("bat") else 0) + (1.5 if x["chieu"] and x["hp"] <= 2 else 0) + min(2, .3 * x.get("so_bat", 0)), 2)
    return pt


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tep"); p.add_argument("-o", "--ra", required=True); p.add_argument("--mon"); p.add_argument("--id"); p.add_argument("--may"); p.add_argument("--nut", type=int, default=200000); p.add_argument("--mang", help="file mạng NNUE nếu engine cần"); p.add_argument("--diem", help="JSON: danh sách cửa thắng (0 tới 1) của bên đi trước, một số cho mỗi thế kể cả thế đầu; dùng cho cờ vây với KataGo"); a = p.parse_args(); v = doc(a.tep, a.mon, a.id)
    if a.diem: v["diem"] = json.loads(Path(a.diem).read_text("utf-8"))
    pt = phan_tich(v, a.may, a.nut, a.mang); Path(a.ra).parent.mkdir(parents=True, exist_ok=True); Path(a.ra).write_text(json.dumps(pt, ensure_ascii=False, indent=1) + "\n", "utf-8")
    from collections import Counter
    print(f"{pt['mon']} {pt['id']}: {len(pt['nuoc'])} lượt, {pt['kq']} ({pt['ly']}), chấm bởi {pt['may_cham']}"); print(dict(Counter(k for x in pt["nuoc"] for k in x["nhan"])))
