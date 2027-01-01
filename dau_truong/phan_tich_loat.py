"""Phân tích hàng loạt ván cờ tướng ở mức deep, cất vào ky-pho/co-tuong-phan-tich để mọi máy dùng chung.

  python3 -m dau_truong.phan_tich_loat HD001 HD002        làm các ván này
  python3 -m dau_truong.phan_tich_loat --manh 3/20        phần thứ 3 trong 20 phần của các ván HD chưa có
Kỳ phổ chỉ được đọc. Ván đã có kết quả đúng phiên bản thì bỏ qua."""
import gzip
import json
import sys
import time


def main():
    from studio import phan_tich as P
    from studio.van import Van, tim
    a = sys.argv[1:]; P.KHO_PT.mkdir(parents=True, exist_ok=True)
    if a and a[0] == "--manh": i, n = map(int, a[1].split("/")); ds = [m for m in json.loads((P.GOC / "ky-pho/phan-tich-yeu-cau.json").read_text("utf-8"))["van"]][i::n]
    else: ds = a
    for m in ds:
        v = Van(*tim(m)); f = P.KHO_PT / f"{v.id}-{P._khoa(v, P.BA_BAC['deep'], P.mt.HOI_DONG)}.json.gz"
        if f.exists(): print(m, "đã có", flush=True); continue
        t = time.time(); d = P.phan_tich(v, "deep")
        if len(d["may"]["hoi_dong"]) < len(P.mt.HOI_DONG): print(m, "thiếu engine, không cất:", d["may"]["hoi_dong"], flush=True); continue
        f.write_bytes(gzip.compress(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0)); print(m, len(v.nuoc), "nước", round(time.time() - t), "giây", f.stat().st_size, "byte", flush=True)


if __name__ == "__main__": main()
