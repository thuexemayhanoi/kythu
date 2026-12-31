#!/usr/bin/env python3
"""Làm trọn một tập bằng một lệnh: phân tích, viết lời, chấm, thử lại với hạt khác nếu chưa đạt, rồi (nếu muốn) thu tiếng và khớp giây.

  python3 lam_tap.py ky-pho/co-tuong/CT04.json --may .cache/engine/fairy --kieu shorts --giay 45 --so so-cau.jsonl -o ra/ct04
  python3 lam_tap.py ky-pho/co-up/bo-1/phan-000.jsonl.gz --id 21 --may jqe --ten "Hồng Soái,Hắc Tướng" --tieng -o ra/up21
  python3 lam_tap.py van1.pgn van2.pgn --may .cache/engine/stockfish --kieu dai --giay 900 -o ra/tap-dai

--tieng dùng giong/doc.py của kythu. Xưởng khác: tự thu theo loi-binh.txt rồi chạy dong_bo.py với file mốc giây."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

DAY = Path(__file__).resolve().parent; sys.path.insert(0, str(DAY))
import binh_luan as bl  # noqa: E402
import cham_qa as qa  # noqa: E402
import phan_tich as pp  # noqa: E402


def viet_dat(pts, o, kieu, giay, ti_le, ten=None, so=None, ghi=True, lan=12):
    """Thử nhiều hạt, giữ bản đạt đầu tiên; không bản nào đạt thì giữ bản cao điểm nhất. Trả kết quả chấm."""
    da = [m for x in Path(so).read_text("utf-8").splitlines() for m in json.loads(x)["mau"]] if so and Path(so).exists() else []; nhat = None
    def mot(hat):
        he_so, tong = 1.0, 0
        for _ in range(9):
            ds = bl.viet(pts, giay * bl.CAU_HINH["tu_moi_giay"]["ke"] * he_so * .9, ti_le, kieu, ten, hat, da); moi = bl.dat_gio(ds, bl.CAU_HINH["tu_moi_giay"])
            if abs(moi - giay) <= max(1.5, .03 * giay) or moi == tong and moi < giay: break
            he_so *= min(1.6, max(.6, giay / moi)); tong = moi
        bl.xuat(ds, pts, o, moi, {"kieu": kieu, "ti_le_dat": list(ti_le), "khung": "1080x1920" if kieu == "shorts" else "1920x1080", "hat": hat, "van": [p["id"] for p in pts], "nhan_vat": ten or pts[0].get("ben")}); return qa.cham(o, pts, so, False)
    for h in range(1, lan + 1):
        r = mot(h); vua = kieu != "shorts" or 30 <= r["giay"] <= 60; d = (r["dat"] and vua, r["chuyen_mon"], r["ke_chuyen"] + r["kich_tinh"] - 10 * r["trung_cao_nhat"])
        if nhat is None or d > nhat[0]: nhat = (d, h)
        if d[0]: break
    r = mot(nhat[1]) if h != nhat[1] else r
    if ghi and so and nhat[0][0]: qa.cham(o, pts, so, True)
    return r | {"hat": nhat[1], "dat": nhat[0][0]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tep", nargs="+"); p.add_argument("-o", "--ra", required=True); p.add_argument("--id"); p.add_argument("--mon"); p.add_argument("--may"); p.add_argument("--mang"); p.add_argument("--nut", type=int, default=200000)
    p.add_argument("--kieu", choices=["shorts", "dai"], default="shorts"); p.add_argument("--giay", type=float, default=45); p.add_argument("--ti-le", default="mac-dinh"); p.add_argument("--ten"); p.add_argument("--so"); p.add_argument("--tieng", action="store_true"); a = p.parse_args(); o = Path(a.ra); o.mkdir(parents=True, exist_ok=True); pts, tep = [], []
    if not (30 <= a.giay <= 60 if a.kieu == "shorts" else 480 <= a.giay <= 3600): sys.exit("Shorts từ 30 tới 60 giây, video dài từ 480 tới 3600 giây")
    for i, t in enumerate(a.tep): pt = pp.phan_tich(pp.doc(t, a.mon, a.id), a.may, a.nut, a.mang); f = o / f"phan-tich-{i + 1}.json"; f.write_text(json.dumps(pt, ensure_ascii=False, indent=1) + "\n", "utf-8"); pts.append(pt); tep.append(str(f))
    r = viet_dat(pts, o, a.kieu, a.giay, bl.TI_LE.get(a.ti_le) or tuple(map(int, a.ti_le.split("/"))), [x.strip() for x in a.ten.split(",")] if a.ten else None, a.so)
    print(f"{'ĐẠT' if r['dat'] else 'CHƯA ĐẠT'} (hạt {r['hat']}): chuyên môn {r['chuyen_mon']}, kể chuyện {r['ke_chuyen']}, kịch tính {r['kich_tinh']}, trùng {100 * r['trung_cao_nhat']:.0f} phần trăm, {r['giay']:.0f} giây, tỉ lệ {'/'.join(map(str, r['ti_le']))}"); [print("  -", x["cau"], x["ly_do"]) for x in r["loi"]]
    if a.tieng:
        k = next((q for q in DAY.parents if (q / "giong/doc.py").exists()), None) or sys.exit("không thấy giong/doc.py; thu tiếng riêng rồi chạy dong_bo.py")
        subprocess.run([str(k / ".cache/giong/venv/bin/python"), str(k / "giong/doc.py"), str(o / "loi-binh.txt"), str(o / "tieng")], check=True); subprocess.run([sys.executable, str(DAY / "dong_bo.py"), str(o), str(o / "tieng.json"), "--pt", *tep], check=True)
    sys.exit(not r["dat"])
