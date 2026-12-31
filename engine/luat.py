"""Luật và cách đọc nước đi tiếng Việt cho cờ tướng và cờ vua. Nước cờ tướng ghi kiểu ICCS: cột a-i, hàng 0-9 tính từ phía Đỏ."""
import re
import chess
import pyffish as ff

XQ = "xiangqi"
KHAI_CUOC = {"co-tuong": ff.start_fen(XQ), "co-vua": chess.STARTING_FEN}
_len = lambda m: re.sub(r"([a-i])(\d)", lambda t: t[1] + str(int(t[2]) + 1), m)     # ICCS 0-9 -> máy 1-10
_xuong = lambda m: re.sub(r"\d+", lambda t: str(int(t[0]) - 1), m)                  # máy 1-10 -> ICCS 0-9
QUAN = dict(k="Tướng", a="Sĩ", b="Tượng", n="Mã", r="Xe", c="Pháo", p="Tốt")
QUAN_VUA = dict(K="Vua", Q="Hậu", R="Xe", B="Tượng", N="Mã", P="Tốt")


def hop_le(loai, fen):
    """Mọi nước đi đúng luật ở thế này."""
    return [_xuong(m) for m in ff.legal_moves(XQ, fen, [])] if loai == "co-tuong" else [m.uci() for m in chess.Board(fen).legal_moves]


def di(loai, fen, nuoc):
    """Thế cờ sau khi đi; sai luật thì báo lỗi."""
    if nuoc not in hop_le(loai, fen):
        raise ValueError(f"nước sai luật: {nuoc} ở {fen}")
    if loai == "co-tuong":
        return ff.get_fen(XQ, fen, [_len(nuoc)])
    b = chess.Board(fen); b.push_uci(nuoc); return b.fen()


def dang_chieu(loai, fen):
    return bool(ff.gives_check(XQ, fen, [])) if loai == "co-tuong" else chess.Board(fen).is_check()


def ban(fen):
    """Bàn cờ tướng: {'e0': 'K', ...}, chữ hoa là quân Đỏ."""
    b = {}
    for y, dong in enumerate(fen.split()[0].split("/")):
        x = 0
        for c in dong:
            if c.isdigit(): x += int(c)
            else: b["abcdefghi"[x] + str(9 - y)] = c; x += 1
    return b


def doc_nuoc(loai, fen, nuoc):
    """Cờ tướng: 'Pháo 2 bình 5', 'Xe trước tiến 3'. Cờ vua: 'Hậu h5', 'Mã bắt e5'."""
    if loai == "co-vua":
        b = chess.Board(fen); m = chess.Move.from_uci(nuoc); q = QUAN_VUA[b.piece_at(m.from_square).symbol().upper()]
        if b.is_castling(m): s = "Nhập thành " + ("gần" if b.is_kingside_castling(m) else "xa")
        else:
            cung = [x for x in b.legal_moves if x.to_square == m.to_square and x.from_square != m.from_square and b.piece_type_at(x.from_square) == b.piece_type_at(m.from_square)]
            s = q + (f" {chess.square_name(m.from_square)}" if cung else "") + (" bắt " if b.is_capture(m) else " ") + chess.square_name(m.to_square)
            if m.promotion: s += " phong " + QUAN_VUA[chess.piece_symbol(m.promotion).upper()]
        b.push(m); return s + (", chiếu hết" if b.is_checkmate() else ", chiếu" if b.is_check() else "")
    b = ban(fen); a, z = nuoc[:2], nuoc[2:]; c = b[a]; do = c.isupper(); cot = lambda x: 9 - "abcdefghi".index(x) if do else "abcdefghi".index(x) + 1
    tien = (int(z[1]) - int(a[1])) * (1 if do else -1); cung = sorted((int(o[1]) for o, p in b.items() if p == c and o[0] == a[0]), reverse=do)
    ten = QUAN[c.lower()]
    if len(cung) > 1 and c.lower() in "rncp":      # hai quân cùng cột: gọi trước / sau; ba tốt trở lên: trước, giữa, sau
        i = cung.index(int(a[1])); ten += " " + ("trước" if i == 0 else "sau" if i == len(cung) - 1 else "giữa")
    else: ten += f" {cot(a[0])}"
    if tien == 0: return f"{ten} bình {cot(z[0])}"
    return f"{ten} {'tiến' if tien > 0 else 'thoái'} {cot(z[0]) if c.lower() in 'nab' else abs(tien)}"
