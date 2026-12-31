#!/usr/bin/env python3
"""Thay mốc giây ước tính bằng mốc của file tiếng thật, rồi ghi lại phu-de.srt, timeline.json, chuong.txt.

  .cache/giong/venv/bin/python giong/doc.py ra/tap-1/loi-binh.txt ra/tap-1/tieng     (xưởng kythu, ra tieng.json)
  python3 dong_bo.py ra/tap-1 ra/tap-1/tieng.json --pt ra/phan-tich.json

File mốc là danh sách theo đúng thứ tự câu, mỗi mục có 'dau' và 'cuoi' tính bằng giây ('start'/'end' cũng nhận)."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binh_luan import xuat  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tap"); p.add_argument("moc"); p.add_argument("--pt", nargs="+", required=True); a = p.parse_args()
o = Path(a.tap); kb = json.loads((o / "kich-ban.json").read_text("utf-8")); moc = json.loads(Path(a.moc).read_text("utf-8")); ds = kb.pop("cau"); loi = [x.partition("|")[2].strip() for x in (o / "loi-binh.txt").read_text("utf-8").splitlines() if x.strip()]
if not len(moc) == len(ds) == len(loi): sys.exit(f"số câu lệch: kịch bản {len(ds)}, lời {len(loi)}, tiếng {len(moc)}")
truoc = 0.0
for c, m, t in zip(ds, moc, loi):
    c["cau"], c["dau"], c["cuoi"] = t, float(m.get("dau", m.get("start"))), float(m.get("cuoi", m.get("end")))
    if c["dau"] < truoc - .01 or c["cuoi"] <= c["dau"]: sys.exit(f"mốc giây lùi hoặc rỗng ở câu {c['id']}")
    truoc = c["cuoi"]
kb |= {"moc": "tiếng thật"}; tong = round(ds[-1]["cuoi"], 2); kb.pop("v", None); kb.pop("giay", None); xuat(ds, [json.loads(Path(x).read_text("utf-8")) for x in a.pt], o, tong, kb); print(f"đã khớp {len(ds)} câu, dài {tong:.1f} giây")
