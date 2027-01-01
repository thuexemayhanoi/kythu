"""KỲ THỦ STUDIO: từ kỳ phổ ra video cờ vua, cờ tướng, cờ úp 2D. Chạy CPU, không gọi API trả phí. Xem docs/STUDIO.md."""
import json
import sys
from pathlib import Path

PHIEN_BAN = "1.0.0"
GOC = Path(__file__).resolve().parents[1]
CACHE = GOC / ".cache" / "studio"
SKILL = GOC / "skills" / "wuxia-chess-commentator" / "scripts"
for _p in (GOC, GOC / "ban-co", SKILL):
    if str(_p) not in sys.path: sys.path.insert(0, str(_p))


class LoiStudio(RuntimeError):
    """Lỗi có tên công đoạn, để biết hỏng ở đâu."""
    def __init__(s, cong_doan, loi): super().__init__(f"[{cong_doan}] {loi}"); s.cong_doan = cong_doan


def cau_hinh(ten): return json.loads((GOC / "studio" / "cau-hinh" / f"{ten}.json").read_text("utf-8"))
def ghi(tep, d): tep = Path(tep); tep.parent.mkdir(parents=True, exist_ok=True); tep.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", "utf-8")
def doc(tep): return json.loads(Path(tep).read_text("utf-8"))
