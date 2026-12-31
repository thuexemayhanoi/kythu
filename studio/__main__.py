"""KỲ THỦ STUDIO, dòng lệnh.

  python3 -m studio lam --mon co-vua --van AMS1889_LASBAU --kieu shorts-50-59 --kho ngang
  python3 -m studio kieu | van [--mon co-tuong] | cong --van 100 | loat yeu-cau.json | yeu-cau | do | tai-san | bang | duyet <mã> | anh <mã trận> <lượt>"""
import argparse
import json
import sys

from . import GOC, LoiStudio, cau_hinh, doc, ghi


def main():
    p = argparse.ArgumentParser(prog="studio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="lenh", required=True)
    a = s.add_parser("lam", help="làm một video"); a.add_argument("--mon", choices=["co-vua", "co-tuong", "co-up"]); a.add_argument("--van", nargs="+", required=True); a.add_argument("--kieu", default="shorts-50-59"); a.add_argument("--kho"); a.add_argument("--fps", type=int, default=30); a.add_argument("--chat-luong", default="chuan"); a.add_argument("--phong-cach", default="kiem-hiep"); a.add_argument("--muc"); a.add_argument("--kich-ban"); a.add_argument("--tu-viet", action="store_true"); a.add_argument("--giong", default="kenh"); a.add_argument("--qa", default="day-du", choices=["day-du", "nhanh"]); a.add_argument("--luot", type=int); a.add_argument("--giay", type=float); a.add_argument("--tien-trinh", type=int); a.add_argument("--ra"); a.add_argument("--don", action="store_true", help="xóa phần làm dở sau khi xong")
    s.add_parser("kieu", help="liệt kê 10 kiểu video"); a = s.add_parser("van", help="liệt kê kỳ phổ"); a.add_argument("--mon"); a = s.add_parser("cong", help="cổng QA: đi lại nhiều ván"); a.add_argument("--van", type=int, default=100); a = s.add_parser("loat", help="sản xuất loạt theo tệp yêu cầu"); a.add_argument("tep"); a.add_argument("--manh"); a.add_argument("--ra", default=str(GOC / "ra")); a.add_argument("--lai", type=int, default=2)
    a = s.add_parser("do", help="đo hiệu suất"); a.add_argument("--ra", default=str(GOC / "bao-cao/hieu-suat-studio.json")); s.add_parser("tai-san", help="ghi Master Matrix tài sản và hạng mục"); a = s.add_parser("bang", help="ghi bảng theo dõi"); a.add_argument("--ra", default=str(GOC / "ra")); a.add_argument("--tom-tat", help="ghi thêm bảng điểm dạng Markdown vào tệp này"); a = s.add_parser("bao-cao", help="viết báo cáo QA và hiệu suất từ số đã đo"); a = s.add_parser("yeu-cau", help="kiểm và mở rộng yêu cầu sản xuất cho GitHub Actions"); a.add_argument("--goc", required=True); a.add_argument("--ra", required=True); a.add_argument("--github"); a = s.add_parser("duyet", help="tạo phiếu duyệt hình cho một video đã dựng"); a.add_argument("thu_muc"); a.add_argument("--thiet-ke", type=float, required=True); a.add_argument("--chuyen-dong", type=float, required=True); a.add_argument("--hieu-ung", type=float, required=True); a.add_argument("--nguoi", required=True); a.add_argument("--ghi-chu", default="{}"); a.add_argument("--hold")
    a = s.add_parser("anh", help="xuất một ảnh thế cờ"); a.add_argument("van"); a.add_argument("luot", type=int); a.add_argument("--kho", default="ngang"); a.add_argument("-o", default="the-co.png"); x = p.parse_args()
    if x.lenh in ("lam", "loat"): import os; os.dup2(os.open(os.devnull, os.O_RDONLY), 0)          # ffmpeg hay đọc trộm bàn phím, làm hỏng vòng lặp dòng lệnh
    if x.lenh == "lam":
        from . import san_xuat
        m = san_xuat.lam({k: getattr(x, k) for k in ("mon", "van", "kieu", "kho", "fps", "chat_luong", "phong_cach", "muc", "kich_ban", "tu_viet", "luot", "giay", "tien_trinh", "giong", "qa")}, x.ra); x.don and san_xuat.don(x.ra or GOC / "ra" / m["ma"]); [print("  HOLD:", h) for h in m["hold"]]; return m["trang_thai"] in ("HOLD", "CHƯA ĐẠT")
    if x.lenh == "kieu": [print(f"{k:16} {v['ten']}, {v['kho']}, {v['giay'][0]} tới {v['giay'][1]} giây") for k, v in cau_hinh("kieu").items() if k[0] != "_"]
    if x.lenh == "van":
        import csv
        [print(" ".join(f"{v}" for v in r.values() if v)) for r in csv.DictReader(open(GOC / "ky-pho/danh-sach.csv", encoding="utf-8-sig")) if not x.mon or x.mon in " ".join(r.values())]
    if x.lenh == "cong":
        from . import loat
        r = loat.cong(x.van); print(json.dumps(r, ensure_ascii=False, indent=1)); return not r["dat"]
    if x.lenh == "loat":
        from . import loat
        return loat.chay(doc(x.tep), x.ra, x.manh, x.lai)
    if x.lenh == "do":
        from . import loat
        print(json.dumps(loat.do_hieu_suat(x.ra), ensure_ascii=False, indent=1))
    if x.lenh == "tai-san":
        from . import tai_san
        print(json.dumps(tai_san.ghi_matrix(), ensure_ascii=False, indent=1))
    if x.lenh == "bang":
        from . import bang
        print(bang.ghi_bang(x.ra)); x.tom_tat and bang.tom_tat(x.ra, x.tom_tat)
    if x.lenh == "bao-cao":
        from . import bang
        print(bang.ghi_bao_cao())
    if x.lenh == "yeu-cau":
        import os

        from . import loat
        loat.yeu_cau(x.goc, x.ra, os.environ.get("BAM"), x.github)
    if x.lenh == "duyet":
        from . import kiem
        q = doc(f"{x.thu_muc}/qa-report.json"); vt = q["duyet_hinh"].get("van_tay"); f = kiem.DUYET / f"{q['ma']}.json"; ghi(f, {"ma": q["ma"], "van_tay": vt, "nguoi": x.nguoi, "thiet_ke": x.thiet_ke, "chuyen_dong": x.chuyen_dong, "hieu_ung": x.hieu_ung, "ghi_chu": json.loads(x.ghi_chu), "hold": x.hold}); print(f)
    if x.lenh == "anh":
        from PIL import Image

        from . import ban_ve, quan_ve
        from .van import Van, tim
        import cv2
        v = Van(*tim(x.van)); bc = ban_ve.BoCuc(v.mon, x.kho); im = ban_ve.nen_ban(bc); c, inv = quan_ve.lop_quan(bc, v.the[x.luot]); a, b, d, e = bc.hop(12); r = im[b:e, a:d]; cv2.add(cv2.multiply(r, inv, scale=1 / 255), c, dst=r); Image.fromarray(im).save(x.o); print(x.o)


if __name__ == "__main__":
    try: sys.exit(int(bool(main())))
    except LoiStudio as e: sys.exit(f"LỖI {e}")
