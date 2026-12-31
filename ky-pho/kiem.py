"""Kiểm mọi ván trong kho rồi ghi danh-sach.csv. Chạy: python3 ky-pho/kiem.py
Kiểm: từng nước đúng luật, ván hết bằng chiếu bí thì kết quả phải khớp, không có hai ván trùng chuỗi nước."""
import csv, json, sys
from pathlib import Path
import chess.pgn
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "engine"))
from luat import KHAI_CUOC, dang_chieu, di, hop_le


def doc(p):
    """Đọc một ván bất kỳ loại nào về cùng một dạng."""
    if p.suffix == ".json":
        g = json.loads(p.read_text("utf-8")); k = "co-tuong"
        return dict(ma=p.stem, loai=k, tien=g["red"]["name"], hau=g["black"]["name"], nam=str(g.get("year") or ""), giai=g["event"], ket_qua=g["result"], nuoc=g["moves"], nguon=" ".join(s["url"] for s in g["sources"]))
    with p.open(encoding="utf-8") as f: g = chess.pgn.read_game(f)
    if g.errors: raise ValueError(f"{p.name}: {g.errors}")
    h = g.headers; return dict(ma=p.stem, loai="co-vua", tien=h["White"], hau=h["Black"], nam=h["Date"][:4].strip("?"), giai=h["Event"], ket_qua=h["Result"], nuoc=[m.uci() for m in g.mainline_moves()], nguon=h.get("Source", ""))


def main():
    hang, thay, loi = [], {}, []
    for p in sorted((D / "co-tuong").glob("*.json")) + sorted((D / "co-vua").glob("*.pgn")):
        g = doc(p); fen = KHAI_CUOC[g["loai"]]
        try:
            for m in g["nuoc"]: fen = di(g["loai"], fen, m)
        except ValueError as e: loi.append(f"{p.name}: {e}"); continue
        het = not hop_le(g["loai"], fen); bi = het and dang_chieu(g["loai"], fen)
        if bi and g["ket_qua"] != ("0-1" if fen.split()[1] == "w" else "1-0"): loi.append(f"{p.name}: chiếu bí nhưng ghi {g['ket_qua']}")
        khoa = (g["loai"], tuple(g["nuoc"]))
        if khoa in thay: loi.append(f"{p.name}: trùng {thay[khoa]}")
        thay[khoa] = p.name; n = len(g.pop("nuoc")); hang.append({**g, "luot": n, "chieu_bi": "có" if bi else ""})
    with (D / "danh-sach.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, ["ma", "loai", "tien", "hau", "nam", "giai", "ket_qua", "luot", "chieu_bi", "nguon"]); w.writeheader(); w.writerows(hang)
    for k in ("co-tuong", "co-vua"): print(k, sum(h["loai"] == k for h in hang), "ván")
    print("\n".join(loi) or "Mọi nước đều đúng luật, không ván trùng"); sys.exit(bool(loi))


if __name__ == "__main__": main()
