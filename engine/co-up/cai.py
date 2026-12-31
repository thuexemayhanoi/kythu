#!/usr/bin/env python3
"""Lấy đúng commit đã ghim, dựng và kiểm các engine cờ úp ghi trong engines.json, đặt ở .cache/engine/co-up.
  python3 engine/co-up/cai.py               mọi engine, engine nào hỏng thì báo và làm tiếp
  python3 engine/co-up/cai.py jqe maskfish  chỉ những engine này, hỏng là dừng
Engine có hằng số hòa 80 lượt được dựng bản gốc để kiểm chữ ký, rồi mới sửa thành 120 cho đúng luật Việt Nam và dựng lại."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]; K = Path(os.environ.get("KHO_ENGINE", GOC / ".cache/engine")) / "co-up"
DS = json.loads(Path(__file__).with_name("engines.json").read_text("utf-8"))["engine"]
thay = lambda s: s.replace("{k}", str(K)).replace("{j}", str(os.cpu_count() or 2)).replace("{kho}", str(GOC))


def chay(lenh, o, vao=None):
    p = subprocess.run(["bash", "-euo", "pipefail", "-c", thay(lenh)], cwd=o, input=vao, text=True, stdout=-1, stderr=subprocess.STDOUT)
    if p.returncode: raise RuntimeError(f"lỗi khi chạy: {lenh}\n{p.stdout[-1500:]}")
    return p.stdout


def cai(ma):
    e, o = DS[ma], K / ma; dau = o / ".xong"; van_tay = hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest()
    if dau.exists() and dau.read_text() == van_tay: return "đã có"
    for c in e.get("can", []): cai(c)
    o.mkdir(parents=True, exist_ok=True)
    if not (o / ".git").exists(): chay(f"git init -q . && git remote add origin {e['nguon']}", o)
    chay(f"git fetch -q --depth 1 origin {e['commit']} && git checkout -q -f --detach FETCH_HEAD", o)
    if chay("git rev-parse HEAD", o).strip() != e["commit"]: raise RuntimeError("sai commit")
    for l in e["dung"]: chay(l, o)
    for t, m in e.get("tep", {}).items():
        if hashlib.sha256((o / t).read_bytes()).hexdigest() != m: raise RuntimeError(f"{t} sai mã sha256")
    if "kiem" in e:
        dat = "".join(f"setoption name {k} value {thay(v)}\n" for k, v in e["tuy_chon"].items()); ra = chay(thay(e["lenh"][0]), o, f"uci\n{dat}isready\n{e['kiem']['lenh']}\nquit\n")
        if e["kiem"]["cho"] not in ra: raise RuntimeError(f"chữ ký bench sai, chờ {e['kiem']['cho']!r}: {ra[-300:]}")
    if "sua_luat" in e:
        t = o / e["sua_luat"]; s = t.read_text("utf-8"); cu, moi = "NO_CAPTURE_LIMIT = 80", "NO_CAPTURE_LIMIT = 120"
        if s.count(cu) != 1: raise RuntimeError(f"không thấy hằng số hòa 80 lượt trong {t.name}")
        t.write_text(s.replace(cu, moi), "utf-8")
        for l in e.get("dung_sau_sua", [l for l in e["dung"] if "--build" in l and "release" not in l]): chay(l, o)
    dau.write_text(van_tay); return "dựng xong"


if __name__ == "__main__":
    chon, hong = sys.argv[1:] or list(DS), 0; K.mkdir(parents=True, exist_ok=True)
    for ma in chon:
        try: print(f"{ma:10} {cai(ma)}", flush=True)
        except Exception as l:
            hong += 1; print(f"{ma:10} HỎNG: {l}", flush=True)
            if sys.argv[1:]: sys.exit(1)
    sys.exit(hong == len(chon))
