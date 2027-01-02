"""Cờ úp (Jieqi): luật, xáo quân, lật quân, xác suất và trọng tài.

Bàn: 90 ký tự, ô = hàng*9 + cột, hàng 0 là hàng cuối phía Đỏ. Chữ hoa là Đỏ, chữ thường là Đen, X/x là quân úp, '.' là ô trống.
Quân: K Tướng, A Sĩ, B Tượng, N Mã, R Xe, C Pháo, P Tốt. Danh tính quân úp nằm riêng ở self._that, không bao giờ vào vi_tri() hay fen().
Phần xét đuổi dai (_duoi) chuyển từ native/chase.cpp của jqe (MIT, © 2026 Devin O'Keefe). Nguồn từng điều luật: docs/LUAT-CO-UP.md."""
import hashlib
import json
from pathlib import Path

from .tro_choi import SaiLuat, TroChoi

COT = "abcdefghi"; KHO = "RRNNBBAACCPPPPP"; THU_TU = "RACPNB"        # THU_TU: thứ tự bể quân trong FEN kiểu Pikafish
O_UP = [0, 1, 2, 3, 5, 6, 7, 8, 19, 25, 27, 29, 31, 33, 35]         # 15 ô xuất phát của Đỏ, trừ Tướng
VAI = {o: v for o, v in zip(O_UP, "RNBAABNRCCPPPPP")}; VAI.update({(9 - o // 9) * 9 + o % 9: v for o, v in list(VAI.items())})
LUAT = json.loads((Path(__file__).parent / "luat_co_up.json").read_text("utf-8"))
ten_o = lambda o: COT[o % 9] + str(o // 9)
so_o = lambda s: COT.index(s[0]) + 9 * int(s[1])


def _bang():
    trong = lambda c, h: 0 <= c < 9 and 0 <= h < 10
    tia, ma, tuong, si, vua, tot = [], [], [], [], [], [[], []]
    for o in range(90):
        c, h = o % 9, o // 9
        tia.append([[(h + dh * k) * 9 + c + dc * k for k in range(1, 10) if trong(c + dc * k, h + dh * k)] for dc, dh in ((1, 0), (-1, 0), (0, 1), (0, -1))])
        ma.append([((h + (dh // 2 if abs(dh) == 2 else 0)) * 9 + c + (dc // 2 if abs(dc) == 2 else 0), (h + dh) * 9 + c + dc)
                   for dc in (-2, -1, 1, 2) for dh in (-2, -1, 1, 2) if abs(dc) != abs(dh) and trong(c + dc, h + dh)])
        tuong.append([((h + dh) * 9 + c + dc, (h + 2 * dh) * 9 + c + 2 * dc) for dc in (-1, 1) for dh in (-1, 1) if trong(c + 2 * dc, h + 2 * dh)])
        si.append([(h + dh) * 9 + c + dc for dc in (-1, 1) for dh in (-1, 1) if trong(c + dc, h + dh)])
        cung = lambda c, h: 3 <= c <= 5 and (h <= 2 or h >= 7)
        vua.append([(h + dh) * 9 + c + dc for dc, dh in ((1, 0), (-1, 0), (0, 1), (0, -1)) if trong(c + dc, h + dh) and cung(c, h) and cung(c + dc, h + dh)])
        for b, d in ((0, 1), (1, -1)):
            qua = h >= 5 if b == 0 else h <= 4
            tot[b].append([(h + dh) * 9 + c + dc for dc, dh in [(0, d)] + ([(1, 0), (-1, 0)] if qua else []) if trong(c + dc, h + dh)])
    return tia, ma, tuong, si, vua, tot


TIA, MA, TUONG, SI, VUA, TOT = _bang()
CUNG = {h * 9 + c for h in (0, 1, 2, 7, 8, 9) for c in (3, 4, 5)}


def xao(hat):
    """Xáo 15 quân mỗi bên từ hạt giống 64 bit, trả hai chuỗi theo thứ tự O_UP. Cách xáo 'sha256-fy32-v1' trùng jqe nên đọc được kho ván của họ."""
    ra = []
    for mau in (b"red", b"black"):
        def tu():
            k = 0
            while True:
                d = hashlib.sha256(b"jieqi/setup/v1\0" + hat.to_bytes(8, "little") + mau + b"\0" + k.to_bytes(8, "little")).digest(); k += 1
                yield from (int.from_bytes(d[i:i + 4], "little") for i in range(0, 32, 4))
        so, q = tu(), list(KHO)
        for i in range(14, 0, -1):
            n = i + 1; gioi = (1 << 32) // n * n
            while (x := next(so)) >= gioi: pass
            q[i], q[x % n] = q[x % n], q[i]
        ra.append("".join(q))
    return tuple(ra)


def vai(b, o):
    """Cách đi của quân ở ô o: quân úp đi theo ô xuất phát nó đang đứng."""
    p = b[o]; return VAI[o] if p in "Xx" else p.upper()


def _dich(b, o):
    """Ô đích theo hình học, chưa xét tướng bị chiếu."""
    p = b[o]; do = p.isupper(); up = p in "Xx"; v = vai(b, o); ta = str.isupper if do else str.islower
    if v in "RC":
        for t in TIA[o]:
            ngoi = False
            for d in t:
                q = b[d]
                if not ngoi:
                    if q == ".": yield d
                    elif v == "R":
                        if not ta(q): yield d
                        break
                    else: ngoi = True
                elif q != ".":
                    if not ta(q): yield d
                    break
    elif v == "N": yield from (d for can, d in MA[o] if b[can] == "." and not ta(b[d]))
    elif v == "B": yield from (d for can, d in TUONG[o] if b[can] == "." and not ta(b[d]) and not (up and (d // 9 >= 5) == do))
    elif v == "A": yield from (d for d in SI[o] if not ta(b[d]) and not (up and d not in CUNG))
    elif v == "K": yield from (d for d in VUA[o] if not ta(b[d]))
    else: yield from (d for d in TOT[0 if do else 1][o] if not ta(b[d]))


def bi_chieu(b, ben):
    """Tướng của ben có đang bị ăn được không, kể cả lộ mặt tướng. Quân úp không với tới cung đối phương nên chỉ làm ngòi hoặc vật cản."""
    o = b.index("K" if ben == 0 else "k"); dich = str.lower if ben == 0 else str.upper
    r, c, n, e, a, k, p = map(dich, "RCNBAKP")
    for t in TIA[o]:
        dem = 0
        for d in t:
            q = b[d]
            if q == ".": continue
            dem += 1
            if dem == 1 and (q == r or q == k and d % 9 == o % 9): return True
            if dem == 2:
                if q == c: return True
                break
    oc, oh = o % 9, o // 9
    for dc, dh in ((-2, -1), (-2, 1), (2, -1), (2, 1), (-1, -2), (1, -2), (-1, 2), (1, 2)):       # Mã: vật cản nằm sát Mã, không sát Tướng
        c2, h2 = oc + dc, oh + dh
        if 0 <= c2 < 9 and 0 <= h2 < 10 and b[h2 * 9 + c2] == n and b[(h2 - (dh // 2 if abs(dh) == 2 else 0)) * 9 + c2 - (dc // 2 if abs(dc) == 2 else 0)] == ".": return True
    if any(b[can] == "." and b[d] == e for can, d in TUONG[o]) or any(b[d] == a for d in SI[o]): return True
    return any(b[d] == p and o in TOT[1 - ben][d] for t in TIA[o] for d in t[:1])


def _an_toan(b, o, d, ben):
    p, q = b[o], b[d]; b[d], b[o] = p, "."
    try: return not bi_chieu(b, ben)
    finally: b[o], b[d] = p, q


def cac_nuoc(b, ben):
    """Sinh mọi nước đúng luật (từ, đến)."""
    ta = str.isupper if ben == 0 else str.islower
    for o in range(90):
        if ta(b[o]):
            for d in _dich(b, o):
                if _an_toan(b, o, d, ben): yield o, d


# --- đuổi dai: những quân đối phương đang bị ben dọa bắt không công bằng (chuyển từ native/chase.cpp của jqe, MIT) ---
def _duoi(ban, ben):
    b = [VAI[o] if p == "X" else VAI[o].lower() if p == "x" else p for o, p in enumerate(ban)]
    ta = str.isupper if ben == 0 else str.islower; phe = lambda p: 0 if p.isupper() else 1

    def hinh(b, o, d):       # quân ở o có ăn được ô d theo hình học (coi mọi quân đã ngửa)
        p = b[o]; v = p.upper(); dc, dh = d % 9 - o % 9, d // 9 - o // 9
        if v in "RC":
            if dc and dh: return False
            s = (1 if dc > 0 else -1) if dc else (9 if dh > 0 else -9); n = sum(b[x] != "." for x in range(o + s, d, s)); return n == (0 if v == "R" else 1) or v == "C" and b[d] == "." and n == 0
        if v == "N": return any(d == z and b[c] == "." for c, z in MA[o])
        if v == "B": return any(d == z and b[c] == "." for c, z in TUONG[o])
        if v == "A": return d in SI[o]
        if v == "K": return d in VUA[o]
        return d in TOT[phe(p)][o]

    def bi_doa(b, ben):      # như bi_chieu nhưng Tướng địch tính như Xe theo cả hàng lẫn cột
        o = b.index("K" if ben == 0 else "k")
        for x in range(90):
            p = b[x]
            if p == "." or phe(p) == ben: continue
            if p in "Kk":
                dc, dh = o % 9 - x % 9, o // 9 - x // 9
                if not (dc and dh):
                    s = (1 if dc > 0 else -1) if dc else (9 if dh > 0 else -9)
                    if all(b[y] == "." for y in range(x + s, o, s)): return True
            elif hinh(b, x, o): return True
        return False

    def an_duoc(b, o, d):
        p, q = b[o], b[d]
        if o == d or p == "." or q == "." or q in "Kk" or phe(p) == phe(q) or not hinh(b, o, d): return False
        c = b[:]; c[d], c[o] = p, "."; return not bi_doa(c, phe(p))

    k = b.index("K" if ben == 0 else "k"); ung, bo, duong = [], set(), {}
    for o in range(90):      # quân địch đang ghim quân ta trước Tướng
        p = b[o]
        if p == "." or ta(p): continue
        v = p.upper(); dc, dh = k % 9 - o % 9, k // 9 - o // 9; ax, ay = abs(dc), abs(dh); s = lambda n: (n > 0) - (n < 0)
        if v in "RCK" and (not dc or not dh): b1 = s(dc) + 9 * s(dh); l = set(range(o + b1, k, b1))
        elif v == "N" and {ax, ay} == {1, 2}: l = {o + (s(dc) if ax == 2 else 9 * s(dh))}
        elif v == "B" and ax == ay == 2: l = {o + dc // 2 + 9 * (dh // 2)}
        else: continue
        ung.append(o); duong[o] = l
        if v != "C": bo.add(o)
    ghim, ke_ghim = set(), set()
    for o in ung:
        phao = b[o].upper() == "C"; man = {x for x in duong[o] if b[x] != "." and (phao or x not in bo)}
        if len(man) == (2 if phao else 1):
            ghim |= man
            if any(ta(b[x]) for x in man): ke_ghim.add(o)
    ra = set()
    for d in range(90):
        q = b[d]
        if q in ".Kk" or ta(q): continue
        for o in range(90):
            p = b[o]
            if p == "." or not ta(p) or p.upper() in "KP": continue
            if o in ghim:
                if d not in ke_ghim: continue
            elif q.upper() == "P" and (d // 9 <= 4 if q.isupper() else d // 9 >= 5): continue
            if not an_duoc(b, o, d): continue
            v, w = p.upper(), q.upper()
            if not (v in "NC" and w == "R" or v in "AB" and w in "RNC"):       # dọa quân lớn hơn thì vẫn tính dù có quân bảo vệ
                c = b[:]; c[d], c[o] = p, "."
                if any(c[x] != "." and phe(c[x]) == phe(q) and an_duoc(c, x, d) for x in range(90)): continue
                if v == w and an_duoc(b, d, o): continue
            ra.add(d); break
    return ra


class CoUp(TroChoi):
    ten = "co-up"

    def __init__(self, hat=None, xep=None, luat="viet-nam", dau=0):
        if (hat is None) == (xep is None): raise ValueError("cần đúng một trong hai: hat (hạt giống) hoặc xep (hai chuỗi 15 quân)")
        self.hat, self.xep, self.luat = hat, tuple(xep or xao(hat)), luat; self.gh = LUAT[luat]
        if any(sorted(x) != sorted(KHO) for x in self.xep): raise ValueError("bộ quân không đủ 15 quân")
        b = ["."] * 90; b[4], b[85] = "K", "k"; self._that = {}
        for o, do, den in zip(O_UP, *self.xep): b[o] = "X"; self._that[o] = do; d = (9 - o // 9) * 9 + o % 9; b[d] = "x"; self._that[d] = den.lower()
        self.b, self.ben, self.dau, self.ket_qua, self.khong_an, self.nuoc = b, dau, dau, None, 0, []          # dau: bên đi trước, vài trang chơi cờ cho Đen đi trước ở ván lượt về
        self.be = [{t: KHO.count(t) for t in THU_TU} for _ in "01"]     # quân chưa lộ của mỗi bên theo mắt mọi người
        self.rieng = [dict.fromkeys(THU_TU, 0) for _ in "01"]           # rieng[i]: quân úp của đối phương mà bên i đã bắt và chỉ bên i biết
        self._gui = ([], []); self._ma = list(range(90)); self._su = [("".join(b), dau, list(self._ma), False)]; self._moc = 0

    # --- điều một bên được biết ---
    def be_quan(self, mat, cua):
        """Bể quân: những danh tính mà quân úp của bên 'cua' còn có thể là, theo mắt bên 'mat'."""
        return {t: n - (self.rieng[mat][t] if cua != mat else 0) for t, n in self.be[cua].items()}

    def xac_suat(self, mat, o):
        """Xác suất từng danh tính của quân úp ở ô o theo mắt bên 'mat'."""
        p = self.b[o if isinstance(o, int) else so_o(o)]
        if p not in "Xx": raise ValueError("ô này không có quân úp")
        k = self.be_quan(mat, 0 if p == "X" else 1); n = sum(k.values()); return {t: v / n for t, v in k.items() if v}

    def fen(self, mat):
        hang = []
        for h in range(9, -1, -1):
            s, n = "", 0
            for p in self.b[h * 9:h * 9 + 9]:
                if p == ".": n += 1
                else: s += (str(n) if n else "") + p; n = 0
            hang.append(s + (str(n) if n else ""))
        be = "".join((t if c == 0 else t.lower()) + str(n) for c in (0, 1) for t, n in self.be_quan(mat, c).items() if n)
        return f"{'/'.join(hang)} {'wb'[self.ben]} {be or '-'} {self.khong_an} {len(self.nuoc) // 2 + 1}"

    def vi_tri(self, ben, dem=False):
        """dem: engine đời Pikafish cũ cần thêm chữ x sau nước chỉ có quân lật, để phân biệt với nước chỉ có quân bị bắt."""
        n = [x + "x" if dem and lat and len(x) == 5 else x for x, lat in self._gui[ben]]; return f"position fen {FEN_DAU if self.dau == 0 else FEN_DAU.replace(' w ', ' b ')}" + (" moves " + " ".join(n) if n else "")

    def doc_nuoc(self, s): return s[:4]

    def the_ban_dau(self):
        return {"hat": None if self.hat is None else str(self.hat), "xep": list(self.xep), "luat": self.luat, **({"dau": self.dau} if self.dau else {})}

    # --- đi quân ---
    def nuoc_hop_le(self): return [] if self.ket_qua else [ten_o(o) + ten_o(d) for o, d in cac_nuoc(self.b, self.ben)]

    def di(self, nuoc):
        """Đi một nước 'h2e2'. Trả {'m', 'l': quân lật ra, 'b': quân bị bắt, 'bu': bắt lúc còn úp, 'x': xác suất lật ra đúng quân đó}."""
        if self.ket_qua: raise SaiLuat("ván đã kết thúc")
        try: o, d = so_o(nuoc[:2]), so_o(nuoc[2:]); dung = len(nuoc) == 4 and 0 <= d < 90
        except (ValueError, IndexError): dung = False
        ben, b = self.ben, self.b
        if not dung or b[o] == "." or b[o].isupper() != (ben == 0) or d not in _dich(b, o) or not _an_toan(b, o, d, ben): raise SaiLuat(f"nước sai luật: {nuoc}")
        p, q = b[o], b[d]; lat = bat = x = None; up = q in "Xx"
        if p in "Xx":
            x = self.xac_suat(ben, o)[self._that[o].upper()]; p = self._that.pop(o); lat = p.upper(); self.be[ben][lat] -= 1
        if q != ".":
            bat = (self._that.pop(d) if up else q).upper()
            if up: self.rieng[ben][bat] += 1
        b[o], b[d] = ".", p; self._ma[d], self._ma[o] = self._ma[o], -1
        chung = nuoc + (p if lat else ""); self._gui[1 - ben].append((chung, bool(lat)))      # đối phương chỉ thấy quân lật ra
        self._gui[ben].append((chung + ((bat if ben else bat.lower()) if bat and up else ""), bool(lat)))      # bên bắt biết thêm quân úp vừa bắt là gì
        self.khong_an = 0 if bat else self.khong_an + 1; self.ben = 1 - ben; chieu = bi_chieu(b, self.ben)
        self._su.append(("".join(b), self.ben, list(self._ma), chieu)); n = len(self._su) - 1
        if bat or lat: self._moc = n
        sk = {"m": nuoc, "l": lat, "b": bat, "bu": bool(bat and up), "x": None if x is None else round(x, 4)}; self.nuoc.append(sk); self._xet(chieu); return sk

    def _xet(self, chieu):
        thua = lambda i, ly: ("0-1" if i == 0 else "1-0", ly)
        if next(cac_nuoc(self.b, self.ben), None) is None: self.ket_qua = thua(self.ben, "chiếu bí" if chieu else "hết nước đi"); return
        ly = self._lap() if self.gh.get("xet_lap", True) else None
        if ly: self.ket_qua = ("1/2-1/2", "lặp thế ba lần") if ly == "hoa" else thua(ly[0], ly[1]); return
        if self.khong_an >= self.gh["hoa_khong_an"]: self.ket_qua = ("1/2-1/2", f"{self.gh['hoa_khong_an']} lượt không bắt quân")

    def _lap(self):
        """Thế xuất hiện lần thứ ba: bên chiếu dai hoặc đuổi dai một phía thua, còn lại hòa."""
        s, n = self._su, len(self._su) - 1; trung = [i for i in range(n - 4, self._moc - 1, -2) if s[i][0] == s[n][0]]
        if len(trung) < 2: return None
        dau = trung[1]; chieu = [all(s[i + 1][3] for i in range(dau, n) if s[i][1] == c) for c in (0, 1)]
        if any(chieu): return "hoa" if all(chieu) else (chieu.index(True), "chiếu dai")
        if not self.gh["cam_duoi_dai"] or any(s[i + 1][3] for i in range(dau, n)): return "hoa"
        chung = [None, None]
        for i in range(dau, n):
            c = s[i][1]; doa = lambda j: {s[j][2][o] for o in _duoi(s[j][0], c)}; moi = doa(i + 1) - doa(i); chung[c] = moi if chung[c] is None else chung[c] & moi
        duoi = [bool(x) for x in chung]
        return "hoa" if duoi[0] == duoi[1] else (duoi.index(True), "đuổi dai")


FEN_DAU = "xxxxkxxxx/9/1x5x1/x1x1x1x1x/9/9/X1X1X1X1X/1X5X1/9/XXXXKXXXX w R2A2C2P5N2B2r2a2c2p5n2b2 0 1"
