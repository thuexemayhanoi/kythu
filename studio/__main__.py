"""KỲ THỦ STUDIO, dòng lệnh.

  python3 -m studio lam --mon co-vua --van AMS1889_LASBAU --kieu shorts-50-59 --kho ngang
  python3 -m studio kenh | kenh tiep 6 | kenh xem KV002 | kenh viet KV002 | kenh lam KV002 | kenh day KV002 KU004 | kenh kiem | kenh xuat
  python3 -m studio kieu | van [--mon co-tuong] | cong --van 100 | loat yeu-cau.json | yeu-cau | do | tai-san | bang | duyet <mã> | anh <mã trận> <lượt>"""
import argparse
import json
import sys
from pathlib import Path

from . import GOC, LoiStudio, cau_hinh, doc, ghi


def main():
    p = argparse.ArgumentParser(prog="studio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="lenh", required=True)
    a = s.add_parser("lam", help="làm một video"); a.add_argument("--mon", choices=["co-vua", "co-tuong", "co-up"]); a.add_argument("--van", nargs="+"); a.add_argument("--clip", help="mã trong bảng kênh, ví dụ KV002"); a.add_argument("--kieu"); a.add_argument("--kho"); a.add_argument("--fps", type=int, default=30); a.add_argument("--chat-luong", default="chuan"); a.add_argument("--phong-cach", default="kiem-hiep"); a.add_argument("--muc"); a.add_argument("--kich-ban"); a.add_argument("--tu-viet", action="store_true"); a.add_argument("--giong", default="kenh"); a.add_argument("--qa", default="day-du", choices=["day-du", "nhanh"]); a.add_argument("--intro", choices=["theo-kieu", "co", "khong"]); a.add_argument("--luot", type=int); a.add_argument("--giay", type=float); a.add_argument("--tien-trinh", type=int); a.add_argument("--ra"); a.add_argument("--don", action="store_true", help="xóa phần làm dở sau khi xong")
    s.add_parser("kieu", help="liệt kê các kiểu video"); a = s.add_parser("van", help="liệt kê kỳ phổ"); a.add_argument("--mon"); a = s.add_parser("cong", help="cổng QA: đi lại nhiều ván"); a.add_argument("--van", type=int, default=100); a = s.add_parser("loat", help="sản xuất loạt theo tệp yêu cầu"); a.add_argument("tep"); a.add_argument("--manh"); a.add_argument("--ra", default=str(GOC / "ra")); a.add_argument("--lai", type=int, default=2)
    a = s.add_parser("do", help="đo hiệu suất"); a.add_argument("--ra", default=str(GOC / "bao-cao/hieu-suat-studio.json")); s.add_parser("tai-san", help="ghi Master Matrix tài sản và hạng mục"); a = s.add_parser("bang", help="ghi bảng theo dõi"); a.add_argument("--ra", default=str(GOC / "ra")); a.add_argument("--tom-tat", help="ghi thêm bảng điểm dạng Markdown vào tệp này"); a = s.add_parser("bao-cao", help="viết báo cáo QA và hiệu suất từ số đã đo"); a = s.add_parser("yeu-cau", help="kiểm và mở rộng yêu cầu sản xuất cho GitHub Actions"); a.add_argument("--goc", required=True); a.add_argument("--ra", required=True); a.add_argument("--github"); a = s.add_parser("duyet", help="tạo phiếu duyệt hình cho một video đã dựng"); a.add_argument("thu_muc"); a.add_argument("--thiet-ke", type=float, required=True); a.add_argument("--chuyen-dong", type=float, required=True); a.add_argument("--hieu-ung", type=float, required=True); a.add_argument("--nguoi", required=True); a.add_argument("--ghi-chu", default="{}"); a.add_argument("--hold")
    a = s.add_parser("kenh", help="bảng clip của kênh"); a.add_argument("viec", nargs="?", default="", choices=["", "tiep", "xem", "viet", "lam", "day", "seo", "kiem", "xuat"]); a.add_argument("gi", nargs="*"); a.add_argument("--mon", choices=["co-vua", "co-tuong", "co-up"]); a.add_argument("--kho", nargs="*"); a.add_argument("--ra", default=str(GOC / "ra"))
    a = s.add_parser("don", help="clip mẫu bộ đòn ăn quân, không lời"); a.add_argument("--mon", nargs="*", default=["co-tuong", "co-up", "co-vua"]); a.add_argument("--kho", default="doc")
    a = s.add_parser("intro", help="intro 10 giây cho từng môn, hoặc gắn intro vào đầu một video"); a.add_argument("--mon", nargs="*", default=["co-tuong", "co-up", "co-vua"]); a.add_argument("--kho", nargs="*", default=["ngang"]); a.add_argument("--gan"); a.add_argument("--srt"); a.add_argument("--ra")
    a = s.add_parser("seo", help="soát bộ SEO của video: SRT khớp lời, JPG ảnh bìa, JSON tiêu đề, mô tả, từ khóa, hashtag"); a.add_argument("thu_muc", nargs="+")
    a = s.add_parser("anh", help="xuất một ảnh thế cờ"); a.add_argument("van"); a.add_argument("luot", type=int); a.add_argument("--kho", default="ngang"); a.add_argument("-o", default="the-co.png"); x = p.parse_args()
    if x.lenh in ("lam", "loat", "kenh"): import os; os.dup2(os.open(os.devnull, os.O_RDONLY), 0)          # ffmpeg hay đọc trộm bàn phím, làm hỏng vòng lặp dòng lệnh
    if x.lenh == "intro":
        from . import mo_dau
        if x.gan: print(mo_dau.gan_video(x.gan, x.ra, x.srt, x.mon[0] if len(x.mon) == 1 else None)); return
        for m in x.mon:
            for k in x.kho: f, d = mo_dau.dung(m, k, x.ra); print(f"{f}  {d['lufs']} LUFS, đỉnh {d['dinh_that_dbtp']} dBTP", flush=True)
        return
    if x.lenh == "don":
        from . import mau_don
        for m in x.mon: f, g, d = mau_don.dung(m, x.kho); print(f"{f.relative_to(GOC)}  {g:.1f} giây  {d['lufs']} LUFS")
        return
    if x.lenh == "lam":
        from . import san_xuat
        m = san_xuat.lam({k: getattr(x, k) for k in ("clip", "mon", "van", "kieu", "kho", "fps", "chat_luong", "phong_cach", "muc", "kich_ban", "tu_viet", "luot", "giay", "tien_trinh", "giong", "qa", "intro")}, x.ra); x.don and san_xuat.don(x.ra or GOC / "ra" / m["ma"]); [print("  HOLD:", h) for h in m["hold"]]; return m["trang_thai"] in ("HOLD", "CHƯA ĐẠT")
    if x.lenh == "kenh": return _kenh(x)
    if x.lenh == "seo":
        from . import seo
        hong = 0
        for d in x.thu_muc: l = seo.kiem_bo(d); hong += bool(l); print(f"{'THIẾU' if l else 'ĐỦ   '} {Path(d).name}"); [print("   ", t) for t in l]
        return hong > 0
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


def _kenh(x):
    from . import kenh, loat
    ma = [m.upper() if kenh.la_ma(m.upper()) else m for m in x.gi]
    if x.viec in ("xem", "viet", "lam", "day") and not ma: raise LoiStudio("kênh", f"thiếu mã clip, ví dụ: python3 -m studio kenh {x.viec} KV002")
    if x.viec == "": print(kenh.tom_tat())
    if x.viec == "tiep": [print(f"{m}  {kenh.tinh_trang(kenh.the(m)):7} {kenh.the(m)['ten_tap']}: {kenh.the(m)['tieu_de']}") for m in kenh.tiep(int(x.gi[0]) if x.gi else 6, x.mon)]
    if x.viec == "xem": print("\n\n".join(map(kenh.xem, ma)))
    if x.viec == "viet": print("\n\n".join(map(kenh.ho_so, ma)))
    if x.viec == "day": print(f"đã ghi {kenh.day(ma, x.kho)}, commit và push tệp này để GitHub dựng")
    if x.viec == "seo": [print(f"đã cất {kenh.cat_seo(r).relative_to(GOC)}") for r in x.gi]
    if x.viec == "xuat": print(kenh.xuat())
    if x.viec == "kiem": loi = kenh.kiem(); print("\n".join(loi) or f"Sạch: {len(kenh.bang())} dòng, ván nào cũng đi lại đúng luật, không trùng mã, tên, tiêu đề"); return bool(loi)
    if x.viec == "lam": return loat.chay({"ten": "bảng kênh", "video": [{"clip": m} | ({"kho": k} if k else {}) for m in ma for k in (x.kho or [None])]}, x.ra)


if __name__ == "__main__":
    try: sys.exit(int(bool(main())))
    except LoiStudio as e: sys.exit(f"LỖI {e}")
