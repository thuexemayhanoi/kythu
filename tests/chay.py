"""Chạy toàn bộ test của kho rồi ghi bao-cao/test-studio.json: tổng, đạt, hỏng, số test theo từng module studio. Số trong báo cáo lấy từ đây."""
import json
import subprocess
import sys
import time
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(GOC)); sys.path.insert(0, str(GOC / "tests"))


class Dem(unittest.TextTestResult):
    def startTest(s, t): super().startTest(t); s.luc = time.time()
    def stopTest(s, t): super().stopTest(t); s.gio = getattr(s, "gio", {}); s.gio[t.id()] = round(time.time() - s.luc, 1)


def main():
    t = time.time(); r = unittest.TextTestRunner(resultclass=Dem, verbosity=1).run(unittest.defaultTestLoader.discover(str(GOC / "tests"))); hong = [i.id() for i, _ in r.failures + r.errors]; tep = {}
    for k in r.gio: tep.setdefault(k.split(".")[0], []).append(k)
    nguon = (GOC / "tests/test_studio.py").read_text("utf-8"); mod = {}
    for f in (GOC / "studio").glob("*.py"):          # test nào gọi tới module nào: đếm theo tên module xuất hiện trong thân test
        n = sum(f"{f.stem}." in b or f"{f.stem}(" in b for b in nguon.split("    def test_")[1:]); mod[f.stem] = n
    k = subprocess.run([sys.executable, "skills/wuxia-chess-commentator/scripts/kiem_thu.py"], cwd=GOC, capture_output=True, text=True); d = {"tong": r.testsRun, "dat": r.testsRun - len(hong) - len(r.skipped), "hong": hong, "bo_qua": [i.id() for i, _ in r.skipped], "theo_tep": {a: len(b) for a, b in tep.items()}, "theo_module": mod, "skill_kiem_thu": "đạt" if not k.returncode else "HỎNG", "giay": round(time.time() - t), "lau_nhat": dict(sorted(r.gio.items(), key=lambda x: -x[1])[:5])}
    (GOC / "bao-cao/test-studio.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(json.dumps({a: b for a, b in d.items() if a != "theo_module"}, ensure_ascii=False, indent=1)); k.returncode and print(k.stdout[-1500:], k.stderr[-1500:]); return bool(hong or k.returncode)


if __name__ == "__main__": sys.exit(main())
