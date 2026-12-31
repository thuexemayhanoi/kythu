"""Đọc, ghi kỳ phổ cờ úp: JSON (đầy đủ nhất), JSONL.gz (kho lớn), PGN mở rộng, WXF mở rộng. Quy ước chi tiết: docs/DINH-DANG-KY-PHO.md.
Mọi ván đọc vào đều qua van.tai_hien(), nên file sai luật hoặc sai quân lật sẽ bị từ chối."""
import gzip
import json
import re
from pathlib import Path

from .co_up import VAI, CoUp, so_o, ten_o
from .tro_choi import SaiLuat
from .van import PHIEN_BAN, dung_lai, tai_hien

LOAI = {"K": "K", "A": "A", "B": "E", "N": "H", "R": "R", "C": "C", "P": "P"}; NGUOC = {v: k for k, v in LOAI.items()}      # chữ quân kiểu WXF: E Tượng, H Mã
MA_LY = {"chiếu bí": "checkmate", "hết nước đi": "no-legal-move", "chiếu dai": "perpetual-check", "đuổi dai": "perpetual-chase", "lặp thế ba lần": "threefold", "120 lượt không bắt quân": "120-ply", "80 lượt không bắt quân": "80-ply"}
LY_MA = {v: k for k, v in MA_LY.items()}


def wxf(v, nuoc):
    """Nước đi kiểu WXF. Quân úp thêm x phía trước và gọi theo vai của ô nó đứng, ví dụ xC2.5: quân úp ở ô Pháo lộ 2 bình 5.
    Từ hai quân ngửa cùng loại trên một lộ: + là quân trước, - là quân sau; từ ba quân: a, b, c... tính từ quân trước.
    Khi hai lộ cùng có quân chồng thì thêm số lộ, ví dụ P+3+1."""
    o, d = so_o(nuoc[:2]), so_o(nuoc[2:4]); p = v.b[o]; do = p.isupper(); lo = lambda c: 9 - c if do else c + 1
    c, h, c2, h2 = o % 9, o // 9, d % 9, d // 9; tien = (h2 - h) * (1 if do else -1)
    if p in "Xx": ten, viTri = "x" + LOAI[VAI[o]], str(lo(c))
    else:
        cung = sorted((x for x in range(c, 90, 9) if v.b[x] == p), reverse=do); k = cung.index(o); ten = LOAI[p.upper()]
        viTri = str(lo(c)) if len(cung) == 1 else "+-"[k] if len(cung) == 2 else "abcde"[k]
        if len(cung) > 1 and any(sum(v.b[x] == p for x in range(y, 90, 9)) > 1 for y in range(9) if y != c): viTri += str(lo(c))      # hai lộ cùng có Tốt chồng thì ghi thêm số lộ
    thang = (VAI[o] if p in "Xx" else p.upper()) in "RCPK"
    return ten + viTri + ("." + str(lo(c2)) if tien == 0 else ("+" if tien > 0 else "-") + str(abs(tien) if thang else lo(c2)))


def tu_wxf(v, s):
    hop = [m for m in v.nuoc_hop_le() if wxf(v, m) == s]
    if len(hop) != 1: raise SaiLuat(f"nước WXF {s!r} {'không có' if not hop else 'mơ hồ'} ở lượt {len(v.nuoc) + 1}")
    return hop[0]


def _duoi_nuoc(n): return ("=" + n["l"] if n.get("l") else "") + ("*" + n["b"] if n.get("bu") else "")      # =N lật ra Mã, *R bắt quân úp là Xe
def _bo_duoi(s):
    m = re.fullmatch(r"(.+?)(?:=([RACPNB]))?(?:\*([RACPNB]))?", s); return m[1], m[2], m[3]


def _tu_nuoc(dau, cac, doc=lambda v, s: s):
    """Dựng bản ghi từ danh sách (nước, lật, bắt úp, phụ), kiểm từng quân lật với bộ quân gốc."""
    bg = {"v": PHIEN_BAN, "mon": "co-up", **dau, "nuoc": []}; v = dung_lai(bg); bg["xep"] = list(v.xep)
    for i, (s, l, b, phu) in enumerate(cac, 1):
        sk = v.di(doc(v, s))
        if sk["l"] != l or (sk["b"] if sk["bu"] else None) != b: raise SaiLuat(f"lượt {i} {s}: quân lật hoặc quân úp bị bắt không khớp bộ quân gốc")
        bg["nuoc"].append({k: x for k, x in {**sk, **phu}.items() if x not in (None, False)})
    bg["n"] = len(bg["nuoc"]); tai_hien(bg); return bg


# --- PGN mở rộng ---
def ghi_pgn(bg):
    t = {"Event": bg.get("giai", "kythu"), "Site": "github.com/thuexemayhanoi/kythu", "Date": bg.get("ngay", "????.??.??"), "Round": str(bg.get("id", "-")), "White": bg["do"], "Black": bg["den"], "Result": bg["kq"],
         "Variant": "Jieqi", "Rules": bg["luat"], **({"Seed": bg["hat"]} if bg.get("hat") is not None else {}), "RedSetup": bg["xep"][0], "BlackSetup": bg["xep"][1], "Termination": MA_LY.get(bg.get("ly"), "unknown"), "Limit": bg.get("gh", "-")}
    ra = []
    for i, n in enumerate(bg["nuoc"]):
        ch = " ".join(f"[%{k} {n[j]}]" for k, j in (("eval", "s"), ("win", "p"), ("depth", "d"), ("reveal", "x")) if j in n)
        ra.append((f"{i // 2 + 1}. " if i % 2 == 0 else "") + n["m"] + _duoi_nuoc(n) + (f" {{{ch}}}" if ch else ""))
    return "\n".join(f'[{k} "{x}"]' for k, x in t.items()) + "\n\n" + "\n".join(ra) + f"\n{bg['kq']}\n"


def doc_pgn(s):
    the = dict(re.findall(r'^\[(\w+) "(.*)"\]$', s, re.M)); than = re.sub(r'^\[\w+ ".*"\]$', "", s, flags=re.M); cac = []
    if the.get("Variant") != "Jieqi": raise SaiLuat("PGN này không phải cờ úp (thiếu Variant Jieqi)")
    for ch, tu in re.findall(r"\{([^}]*)\}|(\S+)", than):
        if ch:
            k = dict(re.findall(r"\[%(\w+) ([^\]]+)\]", ch)); cac[-1][3].update({j: kieu(k[a]) for a, j, kieu in (("eval", "s", int), ("win", "p", float), ("depth", "d", int)) if a in k})
        elif not re.fullmatch(r"\d+\.+|1-0|0-1|1/2-1/2|\*", tu): cac.append((*_bo_duoi(tu), {}))
    dau = {"hat": the.get("Seed"), "xep": [the["RedSetup"], the["BlackSetup"]], "luat": the["Rules"], "do": the["White"], "den": the["Black"], "gh": the.get("Limit"), "kq": the["Result"], "ly": LY_MA.get(the.get("Termination"))}
    return _tu_nuoc(dau, cac)


# --- WXF mở rộng ---
def ghi_wxf(bg):
    v = dung_lai(bg); ra = []
    for n in bg["nuoc"]: ra.append(wxf(v, n["m"]) + _duoi_nuoc(n)); v.di(n["m"])
    dau = [("FORMAT", "WXF"), ("VARIANT", "JIEQI"), ("GAME", bg.get("giai", "kythu")), ("RED", bg["do"]), ("BLACK", bg["den"]), ("DATE", bg.get("ngay", "?")), ("RESULT", bg["kq"]), ("TERMINATION", MA_LY.get(bg.get("ly"), "unknown")),
           ("RULES", bg["luat"]), *([("SEED", bg["hat"])] if bg.get("hat") is not None else []), ("SETUP", " ".join(bg["xep"]))]
    return "\n".join(f"{a:<12}{b}" for a, b in dau) + "\n\nSTART{\n" + "\n".join(f"{i // 2 + 1:>3}. " + "  ".join(f"{x:<11}" for x in ra[i:i + 2]).rstrip() for i in range(0, len(ra), 2)) + "\n}END\n"


def doc_wxf(s):
    dau, than = s.split("START{", 1); t = dict(d.split(None, 1) for d in dau.strip().splitlines() if len(d.split(None, 1)) == 2)
    if t.get("VARIANT", "").strip() != "JIEQI": raise SaiLuat("WXF này không phải cờ úp (thiếu VARIANT JIEQI)")
    cac = [(*_bo_duoi(x), {}) for x in than.split("}END")[0].split() if not re.fullmatch(r"\d+\.", x)]; t = {k: x.strip() for k, x in t.items()}
    return _tu_nuoc({"hat": t.get("SEED"), "xep": t["SETUP"].split(), "luat": t["RULES"], "do": t["RED"], "den": t["BLACK"], "kq": t["RESULT"], "ly": LY_MA.get(t.get("TERMINATION"))}, cac, tu_wxf)


# --- JSON và kho lớn ---
ghi_json = lambda bg: json.dumps(bg, ensure_ascii=False, indent=1) + "\n"
def doc_json(s): bg = json.loads(s); tai_hien(bg); return bg
gon = lambda bg: json.dumps(bg, ensure_ascii=False, separators=(",", ":"))


def doc_kho(tep):
    """Duyệt từng ván trong .jsonl hoặc .jsonl.gz."""
    with (gzip.open if str(tep).endswith(".gz") else open)(tep, "rt", encoding="utf-8") as f:
        for d in f:
            if d.strip(): yield json.loads(d)


def ghi_kho(tep, cac):
    """Ghi .jsonl.gz với mtime 0: cùng dữ liệu thì ra cùng mã sha256."""
    Path(tep).parent.mkdir(parents=True, exist_ok=True)
    with open(tep, "wb") as f, gzip.GzipFile("", "wb", 9, f, mtime=0) as z:
        for bg in cac: z.write((gon(bg) + "\n").encode())


def tu_jqe(r):
    """Chuyển một ván trong JQE Results (MIT, © 2026 Devin O'Keefe) sang bản ghi của kho, theo hồ sơ luật 80 lượt mà họ dùng."""
    if r["reason"] == "TIME_FORFEIT": raise SaiLuat("ván kết thúc vì hết giờ, không có thế cuối theo luật")
    bg = {"v": PHIEN_BAN, "mon": "co-up", "hat": r["seed"], "luat": "thien-thien-80", "do": r["red"], "den": r["black"], "nguon": "JQE Results (MIT)", "nuoc": []}; v = dung_lai(bg); bg["xep"] = list(v.xep)
    for i, n in enumerate(r["moves"], 1):
        sk = v.di(n["m"])
        if sk["l"] != n["r"] or sk["b"] != n["c"]: raise SaiLuat(f"lượt {i}: quân lật hoặc quân bị bắt khác bản gốc")
        bg["nuoc"].append({k: x for k, x in {**sk, "s": n.get("s"), "t": n.get("t")}.items() if x not in (None, False)})
    kq = {1: "1-0", 0: "0-1", .5: "1/2-1/2"}[r["result"]]
    if not v.ket_qua or v.ket_qua[0] != kq: raise SaiLuat(f"kết quả gốc {kq}, trọng tài xử {v.ket_qua}")
    bg["kq"], bg["ly"], bg["n"] = kq, v.ket_qua[1], len(bg["nuoc"]); return bg


DOC = {".json": doc_json, ".pgn": doc_pgn, ".wxf": doc_wxf}; GHI = {".json": ghi_json, ".pgn": ghi_pgn, ".wxf": ghi_wxf}
