#!/usr/bin/env python3
"""Đóng gói một skill thành file .skill chạy được ở nơi không có kho kythu. Skill có phan_tich.py thì kèm luật cờ và phần gọi engine từ dau_truong/.
  python3 skills/dong_goi.py wuxia-chess-commentator [thư mục ra]"""
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]; ten = sys.argv[1]; nguon = GOC / "skills" / ten; ra = Path(sys.argv[2] if len(sys.argv) > 2 else GOC / "skills/goi"); ra.mkdir(parents=True, exist_ok=True)
dau = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", (nguon / "SKILL.md").read_text("utf-8"))
if not dau or dau[1] != ten or len(dau[2]) > 1024 or re.search("[<>]", dau[2]): sys.exit("phần đầu SKILL.md sai: tên, mô tả quá 1024 ký tự, hoặc có ngoặc nhọn")
with tempfile.TemporaryDirectory() as t:
    o = Path(t) / ten; shutil.copytree(nguon, o, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "evals"))
    if (nguon / "scripts/phan_tich.py").exists():                                     # skill tự phân tích ván thì mới cần luật và phần gọi engine
        luat = o / "scripts/luat/dau_truong"; luat.mkdir(parents=True); shutil.copy(GOC / "engine/co-up/LICENSE-jqe-MIT.txt", luat)
        for f in ("__init__.py", "tro_choi.py", "co_up.py", "fairy.py", "dong_co.py", "ky_pho.py", "van.py", "luat_co_up.json"): shutil.copy(GOC / "dau_truong" / f, luat)
    with zipfile.ZipFile(ra / f"{ten}.skill", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(o.rglob("*")):
            if f.is_file(): i = zipfile.ZipInfo(str(f.relative_to(t)), (2027, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = (0o755 if f.suffix == ".py" else 0o644) << 16; z.writestr(i, f.read_bytes())
print(ra / f"{ten}.skill", (ra / f"{ten}.skill").stat().st_size, "byte")
