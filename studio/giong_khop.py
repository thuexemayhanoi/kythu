"""Khớp giọng (Voice Synchronization): đọc từng câu bằng giong/doc.py, đo thời lượng thật, tìm mốc giây của từng dấu ^ trong câu.

Dấu ^ đặt ở đầu mệnh đề, sau dấu phẩy hoặc dấu chấm. Máy đọc nghỉ hơi ở đó, nên mốc lấy đúng chỗ tiếng cất lên lại sau quãng nghỉ gần nhất.
Không tìm được quãng nghỉ thì tính theo số âm tiết và ghi 'uoc' để QA biết."""
import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np

from . import GOC, LoiStudio
from .loi_binh import so_tu

MAY = GOC / ".cache/giong/venv/bin/python"; TOC = {"ke": 4.3, "phan": 4.3, "cao": 4.2}; SR = 48000
co_may = lambda: MAY.exists()


def doc_wav(tep):
    import wave
    with wave.open(str(tep)) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1).astype(np.float32) / 32768; return x, w.getframerate()


def thu(ds, ra, giong="kenh"):
    """Thu cả tập, trả [{'tep', 'dai', 'moc': [(giây trong câu, 'lang' hoặc 'uoc')]}] theo thứ tự câu. Câu đã thu lấy lại từ cache."""
    ra = Path(ra); ra.mkdir(parents=True, exist_ok=True); (ra / "loi-binh.txt").write_text("".join(f"{c['vai']}|{c['cau']}\n" for c in ds), "utf-8")
    if giong == "khong" or not co_may(): return [{"tep": None, "dai": round(so_tu(c["cau"]) / TOC[c["vai"]], 3), "moc": [(so_tu(p) / TOC[c["vai"]], "uoc") for p in _truoc(c["loi"])]} for c in ds]
    r = subprocess.run([str(MAY), str(GOC / "giong/doc.py"), str(ra / "loi-binh.txt"), str(ra / "tieng")], capture_output=True, text=True, env=os.environ | {"KYTHU_GIONG": giong})
    if r.returncode: raise LoiStudio("giọng đọc", (r.stderr or r.stdout).strip()[-400:])
    ra_ = []
    for i, c in enumerate(ds): x, sr = doc_wav(ra / "tieng" / f"{i + 1:03d}.wav"); a, b = _bien(x, sr); ra_.append({"tep": str(ra / "tieng" / f"{i + 1:03d}.wav"), "dai": round(len(x) / sr, 3), "tieng": [round(a, 3), round(b, 3)], "moc": moc(c["loi"], x, sr)})
    return ra_


def _truoc(loi): p = loi.split("^"); return ["".join(p[:i + 1]) for i in range(len(p) - 1)]


def nang_luong(x, sr, cua=.01):
    n = int(sr * cua); k = len(x) // n; e = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)); return np.convolve(e, np.ones(3) / 3, "same")


def _bien(x, sr): e = nang_luong(x, sr); c = np.flatnonzero(e > max(.006, e.max() * .04)); return (c[0] * .01, (c[-1] + 1) * .01) if len(c) else (0.0, len(x) / sr)


def moc(loi, x, sr):
    """Giây xuất phát của từng dấu ^."""
    e = nang_luong(x, sr); a, b = _bien(x, sr); nguong = max(.006, float(np.percentile(e, 90)) * .10); im = e < nguong; lang, i = [], 0
    while i < len(im):
        if im[i]:
            j = i
            while j < len(im) and im[j]: j += 1
            if j - i >= 6 and i * .01 > a and j * .01 < b: lang.append((i * .01, j * .01))
            i = j
        i += 1
    tong = so_tu(loi); dau_cau = lambda s: len(re.findall(r"[,.;:!?]", s)); D = dau_cau(re.sub(r"[.!?]+$", "", loi.replace("^", ""))); truoc = _truoc(loi)
    doan = [None if not p.strip() else a + (b - a) * (so_tu(p) + .9 * dau_cau(p)) / (tong + .9 * D) for p in truoc]          # mỗi dấu câu dài cỡ một âm tiết nghỉ
    ds = [t for t in doan if t is not None]; ghep = _ghep(ds, [g[1] for g in lang]); k = iter(ghep); return [(round(float(a), 3), "lang") if t is None else (round(float(u), 3), "lang") if (u := next(k)) is not None else (round(float(t), 3), "uoc") for t in doan]


def _ghep(ts, gs, han=.55, phat=.45):
    """Ghép mốc ước tính với quãng nghỉ theo đúng thứ tự, mỗi quãng chỉ dùng một lần, tổng độ lệch nhỏ nhất."""
    n, m = len(ts), len(gs); G = [[0.0] * (m + 1) for _ in range(n + 1)]; V = {}
    for i in range(1, n + 1):
        G[i][0] = G[i - 1][0] + phat; V[i, 0] = "bo"
        for j in range(1, m + 1):
            d = abs(ts[i - 1] - gs[j - 1]); cho = [(G[i - 1][j] + phat, "bo"), (G[i][j - 1], "qua")] + ([(G[i - 1][j - 1] + d, "lay")] if d < han else []); G[i][j], V[i, j] = min(cho)
    ra, i, j = [None] * n, n, m
    while i:
        v = V[i, j]
        if v == "lay": ra[i - 1] = gs[j - 1]; i, j = i - 1, j - 1
        elif v == "bo": i -= 1
        else: j -= 1
    return ra


def ghi_srt(cau, tep):
    """Phụ đề rời, mỗi phụ đề tối đa hai dòng 42 ký tự, câu dài thì cắt theo dấu câu và chia giờ theo số chữ."""
    g = lambda s: (lambda ms: f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}")(int(round(s * 1000))); ra = []
    for c in cau:
        doan = [c["cau"]]
        while max(map(len, doan)) > 80:
            i = max(range(len(doan)), key=lambda k: len(doan[k])); s = doan[i]; cho = [m.end() for m in re.finditer(r"[,.;:!?] ", s)] or [m.end() for m in re.finditer(" ", s)]; k = min(cho, key=lambda p: abs(p - len(s) / 2)); doan[i:i + 1] = [s[:k].strip(), s[k:].strip()]
        t, d = c["dau"], c["cuoi"] - c["dau"]; n = sum(map(len, doan))
        for s in doan: e = t + d * len(s) / n; ra.append((t, e, _hai_dong(s))); t = e
    Path(tep).write_text("\n".join(f"{i + 1}\n{g(a)} --> {g(b)}\n{s}\n" for i, (a, b, s) in enumerate(ra)), "utf-8"); return ra


def _hai_dong(s):
    if len(s) <= 42: return s
    k = min((m.start() for m in re.finditer(" ", s)), key=lambda p: abs(p - len(s) / 2)); return s[:k] + "\n" + s[k + 1:]
