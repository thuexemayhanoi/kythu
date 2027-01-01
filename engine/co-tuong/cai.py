#!/usr/bin/env python3
"""Cài engine cờ tướng ghi trong engines.json vào .cache/engine/co-tuong: đúng commit đã ghim, đúng chữ ký, hỏng thì báo chứ không dùng tạm.
  python3 engine/co-tuong/cai.py             các engine trong hội đồng phân tích
  python3 engine/co-tuong/cai.py tat-ca      thêm các engine luyện đấu
  python3 engine/co-tuong/cai.py eleeye      chỉ engine này, hỏng là dừng
Fairy-Stockfish vẫn do engine/cai.sh cài như trước, ở đây chỉ gọi lại. Phần lấy mã, dựng, kiểm dùng chung với engine/co-up/cai.py."""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]; KHO = Path(os.environ.get("KHO_ENGINE", GOC / ".cache/engine")); K = KHO / "co-tuong"; D = json.loads(Path(__file__).with_name("engines.json").read_text("utf-8")); DS = D["engine"]
_s = importlib.util.spec_from_file_location("cai_chung", GOC / "engine/co-up/cai.py"); chung = importlib.util.module_from_spec(_s); _s.loader.exec_module(chung)
chung.K, chung.DS = K, DS; chung.thay = lambda s: s.replace("{k}", str(K)).replace("{c}", str(KHO)).replace("{j}", str(os.cpu_count() or 2)).replace("{kho}", str(GOC))


def cai(ma):
    e = DS[ma]
    if "cai_bang" in e:
        if subprocess.run(["bash", "-c", e["cai_bang"]], cwd=GOC, stdout=subprocess.DEVNULL).returncode: raise RuntimeError(f"hỏng khi chạy {e['cai_bang']}")
        return "đã có"
    if "can_cai" in e: cai(e["can_cai"])
    ra = chung.cai(ma)
    if "cam_tep" in e and (la := [str(p) for p in (K / ma).rglob(e["cam_tep"])]): (K / ma / ".xong").unlink(missing_ok=True); raise RuntimeError(f"có tệp không được phép dùng: {la[:2]}")
    return ra


if __name__ == "__main__":
    a = sys.argv[1:]; chon = D["hoi_dong"] if not a else list(DS) if a == ["tat-ca"] else a; hong = 0; K.mkdir(parents=True, exist_ok=True)
    if la := [m for m in chon if m not in DS]: sys.exit(f"không có engine {la}; chọn: {', '.join(DS)}")
    for ma in chon:
        try: print(f"{ma:10} {cai(ma)}", flush=True)
        except Exception as l:
            hong += 1; print(f"{ma:10} HỎNG: {l}", flush=True)
            if a and a != ["tat-ca"]: sys.exit(1)
    sys.exit(hong == len(chon))
