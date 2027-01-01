"""Đổi kết quả phân tích thành nhận định của người bình: nói thế cờ ra sao và VÌ SAO, lý do đọc thẳng từ bàn cờ nên kiểm lại được. Không con số phần trăm, không điểm, không 'máy bảo'.

ly_do(the, mon, ben)   các lý do có thật khiến bên 'ben' đứng tốt hơn, mạnh nhất đứng trước
nhan_dinh(x, mon, ten) các câu nhận định dùng được cho một nước trong phan-tich.json, câu có lý do đứng trước"""
import random
import re
from pathlib import Path

KHO = Path(__file__).resolve().parents[1] / "kho/chuyen-gia.txt"
TEN = {"co-vua": dict(K="Vua", Q="Hậu", R="Xe", B="Tượng", N="Mã", P="Tốt")}; XQ = dict(K="Tướng", A="Sĩ", B="Tượng", N="Mã", R="Xe", C="Pháo", P="Tốt")
GIA = {"co-vua": dict(Q=9, R=5, B=3, N=3, P=1, K=0)}; GX = dict(R=9, C=4.5, N=4, A=2, B=2, P=1, K=0, X=0); SO = "không một hai ba bốn năm sáu bảy tám chín mười".split()


def kho():
    ra = {}
    for d in KHO.read_text("utf-8").splitlines():
        if d.strip() and d[0] != "#": a, _, c = d.partition("|"); ra.setdefault(a, []).append(c)
    return ra


def doc_ban(the):
    """FEN thành {(cột, hàng từ dưới lên): chữ}. Chữ hoa là bên đi trước."""
    hang = the.split()[0].split("[")[0].split("/"); b = {}
    for y, h in enumerate(hang):
        x = 0
        for so, q in re.findall(r"(\d+)|([A-Za-z])", h):
            if so: x += int(so)
            else: b[x, len(hang) - 1 - y] = q; x += 1
    return b


def _dem(b, ben): d = {}; [d.__setitem__(q.upper(), d.get(q.upper(), 0) + 1) for q in b.values() if q.isupper() == (ben == 0)]; return d


def hon_quan(b, mon, ben):
    """'hơn một Xe và một Tốt' sau khi trừ quân ngang giá; None nếu bên ấy không hơn. Còn quân úp thì không so."""
    if any(q in "Xx" for q in b.values()) and mon == "co-up": return None
    a, z = _dem(b, ben), _dem(b, 1 - ben); g, t = GIA.get(mon, GX), TEN.get(mon, XQ); hieu = {q: a.get(q, 0) - z.get(q, 0) for q in g if q != "K"}
    if sum(g[q] * n for q, n in hieu.items()) < .9: return None
    hon = [f"{SO[n]} {t[q]}" for q, n in hieu.items() if n > 0]; kem = [f"{SO[-n]} {t[q]}" for q, n in hieu.items() if n < 0]; return (" và ".join(hon[:2]), " và ".join(kem[:2])) if hon and len(hon) <= 2 and len(kem) <= 2 else None


MAU = {"co-tuong": ("đỏ", "đen"), "co-up": ("đỏ", "đen"), "co-vua": ("trắng", "đen")}          # lý do gọi bên theo màu quân, để không lặp tên nhân vật trong cùng một câu


def ly_do(the, mon, ben):
    """Chỉ nói điều đếm được, nhìn được trên bàn. Rỗng nghĩa là không thấy lý do nào đủ rõ, người viết đừng tự nghĩ ra."""
    b = doc_ban(the); ta = lambda q: q.isupper() == (ben == 0); mau = MAU.get(mon, ("bên trước", "bên sau")); U, V = (f"quân {m}" if mon in MAU else m for m in (mau[ben], mau[1 - ben])); mu = mau[ben]; ra = []; a, z = _dem(b, ben), _dem(b, 1 - ben)
    if h := hon_quan(b, mon, ben): ra.append((6, f"{U} hơn {h[0]}" + (f", chỉ kém {h[1]}" if h[1] else "")))
    if mon in ("co-tuong", "co-up"):
        sang = lambda o: o[1] >= 5 if ben == 0 else o[1] <= 4; qua = [o for o, q in b.items() if ta(q) and q.upper() in "RNCP" and sang(o)]; cong = [o for o in qua if b[o].upper() in "RNC"]
        if mon == "co-tuong":
            khuyet = {q: 2 - z.get(q, 0) for q in "AB" if z.get(q, 0) < 2}; con = z.get("A", 0) + z.get("B", 0)
            if con == 0: ra.append((5, f"cung của {V} không còn một Sĩ một Tượng nào che"))
            elif con <= 2 and a.get("A", 0) + a.get("B", 0) > con: ra.append((4, f"{V} đã mất {' và '.join(f'{SO[n]} {XQ[q]}' for q, n in khuyet.items())}, cửa cung hở nhiều"))
            if a.get("R") and not z.get("R"): ra.append((5, f"{V} không còn cỗ Xe nào để đỡ"))
        if len(cong) >= 3: ra.append((4, f"{U} có {SO[min(10, len(cong))]} quân mạnh đã sang sông"))
        elif len(qua) >= 3: ra.append((3, f"{U} có {SO[min(10, len(qua))]} quân đã sang sông"))
        tu = next((o for o, q in b.items() if q.upper() == "K" and not ta(q)), None)
        for o, q in b.items():
            if ta(q) and q.upper() == "R":
                buoc = 1 if ben == 0 else -1; duong = [(o[0], y) for y in range(o[1] + buoc, 10 if ben == 0 else -1, buoc)]
                if len(duong) >= 3 and not any(k in b for k in duong): ra.append((3, f"đường trước mặt Xe {mu} thông suốt tới đáy"))
                if tu and abs(o[0] - tu[0]) <= 2 and (o[1] >= 7 if ben == 0 else o[1] <= 2): ra.append((4, f"Xe {mu} đã đứng sát cung"))
            if ta(q) and q.upper() == "P" and tu and abs(o[0] - tu[0]) <= 2 and (7 <= o[1] <= 8 if ben == 0 else 1 <= o[1] <= 2): ra.append((3, f"Tốt {mu} đã áp tới cửa cung"))
    elif mon == "co-vua":
        for o, q in b.items():
            if ta(q) and q.upper() == "R" and not any(x == o[0] and p.upper() == "P" for (x, _), p in b.items()): ra.append((3, f"Xe {mu} chiếm cột mở"))
            if ta(q) and q.upper() == "P" and (o[1] >= 5 if ben == 0 else o[1] <= 2) and not any(p.upper() == "P" and not ta(p) and abs(x - o[0]) <= 1 and (y > o[1] if ben == 0 else y < o[1]) for (x, y), p in b.items()): ra.append((4, f"{U} có Tốt thông đã xuống sâu"))
        tu = next((o for o, q in b.items() if q.upper() == "K" and not ta(q)), None)
        if tu and a.get("Q"):
            che = sum((tu[0] + d, tu[1] + (1 if ben == 1 else -1)) in b and not ta(b[tu[0] + d, tu[1] + (1 if ben == 1 else -1)]) for d in (-1, 0, 1)); gan = sum(ta(q) and q.upper() in "QRBN" and max(abs(x - tu[0]), abs(y - tu[1])) <= 3 for (x, y), q in b.items())
            if che == 0: ra.append((3, f"Vua của {V} đứng giữa trời, trước mặt không còn lá chắn nào"))
            if gan >= 3: ra.append((4, f"{SO[min(10, gan)]} quân của {U} đã vây quanh Vua"))
    return [s for _, s in sorted(dict((t, (d, t)) for d, t in ra).values(), key=lambda x: -x[0])]


def muc(w):
    """Cửa thắng của bên đang hơn đổi thành mức nói: thắng chắc, lớn, nhẹ, cân."""
    p = max(w, 1 - w); return "thang-chac" if p >= .93 else "lon" if p >= .72 else "nhe" if p >= .58 else "can"


def nhan_dinh(x, mon, ten, hat=0, loai=None):
    """x: một nước trong phan-tich.json. Trả danh sách câu dùng được, trộn theo hạt giống để các ván không trùng nhau."""
    w = x.get("wr1"); K = kho(); r = random.Random(f"{hat}|{x['stt']}|{x['m']}"); ra = []
    A, B = ten[x["ben"]], ten[1 - x["ben"]]; bien = x.get("bien") or []; d = {"A": A, "B": B, "n": x["ten"], "tn": x.get("ten_tot") if x.get("tot") != x["m"] else None, "nt": x.get("ten_dap"), "im": None if x.get("bat") or x.get("chieu") else "không bắt quân, không chiếu", "bien": ", rồi ".join(bien[1:3] if x.get("tot") == x["m"] else bien[:3]) if len(bien) > 2 else None}
    if w is not None:
        u = 0 if w >= .5 else 1; d |= {"U": ten[u], "V": ten[1 - u]}; lys = ly_do(x["the"], mon, u) if x.get("the") else []; d["ly"] = lys[0] if lys else None
    het = x.get("het_trong_sau"); d["k"] = (abs(het) + 1) // 2 if het else None
    nhom = [loai] if loai else ["het"] if x.get("het") else (["sat"] if het else []) + ({"sai": ["sai-nang" if x.get("p0") is not None and x["p0"] - x["p1"] >= .3 else "sai"]}.get("sai" if "sai" in x["nhan"] else "", [])) + (["dieu"] if x.get("dieu_thu") else ["hay"] if "hay" in x["nhan"] else []) + (["thi"] if "thi" in x["nhan"] else []) + ([muc(w)] if w is not None else [])
    for g in nhom:
        ds = [c for c in K[g] if all(d.get(k) for k in re.findall(r"\{(\w+)\}", c))]; r.shuffle(ds); ds.sort(key=lambda c: "{ly}" not in c); ra += [c.format(**d) for c in ds]
    return [c[0].upper() + c[1:] for c in ra]
