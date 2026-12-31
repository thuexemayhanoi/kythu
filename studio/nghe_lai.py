"""Nghe lại video thành phẩm bằng máy nhận tiếng nói (faster-whisper, MIT, chạy CPU) để biết giọng có rõ chữ không. Bước phụ, không bắt buộc.

  python3 -m venv .cache/nghe && .cache/nghe/bin/pip install faster-whisper
  .cache/nghe/bin/python studio/nghe_lai.py ra/<mã video> [...]
Ghi lam/nghe-lai.json; chạy lại 'studio lam' thì QA tự đọc. Tỉ lệ khớp tính theo từ, có dấu, nên máy nghe nhầm dấu cũng bị trừ."""
import difflib
import json
import re
import subprocess
import sys
import unicodedata

import numpy as np

SO = dict(zip("0123456789", "không một hai ba bốn năm sáu bảy tám chín".split()))
def chu(s): s = unicodedata.normalize("NFC", s).lower().replace("%", " phần trăm"); return re.findall(r"[^\W\d]+|\d", re.sub(r"(\d)", r" \1 ", s))
bo_dau = lambda s: "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).replace("đ", "d")


def khop(a, b): r = difflib.SequenceMatcher(None, a, b, autojunk=False); return round(sum(x.size for x in r.get_matching_blocks()) / max(1, len(a)), 3)


if __name__ == "__main__":
    from faster_whisper import WhisperModel
    ten = "large-v3-turbo"; may = WhisperModel(ten, device="cpu", compute_type="int8", cpu_threads=2)
    for ra in sys.argv[1:]:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ra}/video.mp4", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768; doan, _ = may.transcribe(x, language="vi", beam_size=5, condition_on_previous_text=False); nghe = " ".join(s.text.strip() for s in doan)
        goc = open(f"{ra}/commentary.txt", encoding="utf-8").read(); a, b = chu(goc), chu(nghe); k = {"khop": khop(a, b), "khop_khong_dau": khop([bo_dau(t) for t in a], [bo_dau(t) for t in b]), "may": f"faster-whisper {ten}, int8", "nghe": nghe}; json.dump(k, open(f"{ra}/lam/nghe-lai.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(ra.rstrip("/").split("/")[-1], k["khop"], k["khop_khong_dau"]); print("  ", nghe)
