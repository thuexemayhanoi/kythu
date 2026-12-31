#!/usr/bin/env python3
"""Dựng lại cả tập từ bản thảo sửa tay: thêm, bớt, đổi thứ tự câu thoải mái.

  python3 soan.py ra/tap-1 ra/tap-1/ban-thao.txt --pt ra/tap-1/phan-tich-1.json

Mỗi dòng: lượt|loại|vai|câu. Nhiều ván thì thêm mã ván ở đầu: ván|lượt|loại|vai|câu.
lượt: câu này nói về lượt nào (0 là lời mở); quân trên hình chạy tới đúng lượt đó. loại: C chuyên môn, CK nước đi kể bằng giọng kiếm hiệp, K kiếm hiệp, X cảm xúc.
vai: ke, phan, cao. Sau đó chạy cham_qa.py, rồi thu tiếng và dong_bo.py như thường."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import binh_luan as bl  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tap"); p.add_argument("ban_thao"); p.add_argument("--pt", nargs="+", required=True); a = p.parse_args()
pts = [json.loads(Path(x).read_text("utf-8")) for x in a.pt]; theo = {x["id"]: x for x in pts}; kb = json.loads((Path(a.tap) / "kich-ban.json").read_text("utf-8")); cu = {c["cau"]: c for c in kb["cau"]}; ds, truoc, da = [], {}, set()
for i, d in enumerate(Path(a.ban_thao).read_text("utf-8").splitlines(), 1):
    if not d.strip() or d[0] == "#": continue
    o = [x.strip() for x in d.split("|")]; o = o if len(o) == 5 else [pts[0]["id"], *o]
    if len(o) != 5 or o[0] not in theo or not o[1].isdigit() or o[2] not in ("C", "CK", "K", "X") or o[3] not in ("ke", "phan", "cao"): sys.exit(f"dòng {i} sai mẫu lượt|loại|vai|câu: {d}")
    van, luot, loai, vai, cau = o[0], int(o[1]), o[2], o[3], o[4]; n = theo[van]["nuoc"]
    if luot > len(n) or luot < truoc.get(van, 0): sys.exit(f"dòng {i}: lượt {luot} vượt quá ván hoặc đi lùi")
    truoc[van] = luot; x = n[luot - 1] if luot else None; moi = luot and (van, luot) not in da; da.add((van, luot)); nhan = next((t for t in bl.THU_TU if t in x["nhan"]), "di") if moi else None
    ds.append({"loai": loai, "cau": cau, "mau": cu.get(cau, {}).get("mau") or bl.bam(cau), "luot": luot, "vai": vai, "cuong_do": 3 if vai == "cao" else 2 if luot and loai != "K" else 1, "nhan": nhan, "van": van})
tong = bl.dat_gio(ds, bl.CAU_HINH["tu_moi_giay"]); bl.xuat(ds, pts, a.tap, tong, {k: kb[k] for k in ("kieu", "ti_le_dat", "khung", "hat", "van", "nhan_vat")}); print(f"{len(ds)} câu, {sum(bl.so_tu(c['cau']) for c in ds)} từ, ước tính {tong:.1f} giây")
