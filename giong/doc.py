"""Đọc lời bình bằng giọng của kênh (VieNeu-TTS, chạy máy nhà, không cần mạng). Cài trước bằng: bash giong/cai.sh

    .cache/giong/venv/bin/python giong/doc.py loi.txt ra/ten-van
loi.txt: mỗi dòng "vai|câu", vai là ke (kể chuyện), phan (phân tích) hoặc cao (cao trào); bỏ trống vai thì hiểu là ke.
Ra: ten-van/001.wav..., ten-van.wav (đã ghép), ten-van.srt và ten-van.json (mốc giây từng câu, dùng để quân chạy khớp lời)."""
import hashlib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]; KHO = GOC / ".cache" / "giong"; SR = 48000
_CH = json.loads((GOC / "giong" / "cau-hinh.json").read_text("utf-8")); _G = _CH["giong"].get(os.environ.get("KYTHU_GIONG") or _CH["mac_dinh"]) or sys.exit(f"không có giọng {os.environ.get('KYTHU_GIONG')!r} trong giong/cau-hinh.json")
GIONG = _G["ten_may"]      # tên giọng chỉ là cấu hình: không đọc, không hiện trên hình, phụ đề hay mô tả
VAI = {k: tuple(v) for k, v in _G["vai"].items()}      # kiểu "Phim chưởng hùng hồn": (độ biểu cảm, tốc độ)
CAM = re.compile("|".join(r"(?<!thượng )" * (g["ten_may"] == "Hải Đăng") + r"[\W_]*".join(map(re.escape, unicodedata.normalize("NFC", g["ten_may"]).casefold().split())) for g in _CH["giong"].values()))
NGHI = {"phan": .28, "ke": .34, "cao": .45}                                   # giây nghỉ sau câu
PHIEN_AM = {k: v for k, v in json.loads((GOC / "giong" / "phien_am.json").read_text("utf-8")).items() if k[0] != "_"}
for _n in json.loads((GOC / "giong" / "tu_dien.json").read_text("utf-8")).values():          # từ điển chuyên môn: cờ vua, cờ tướng, cờ úp, kỳ thủ, địa danh, tọa độ, chiến thuật, tên chiêu
    if isinstance(_n, dict): PHIEN_AM.update({k: v for k, v in _n.items() if k[0] != "_"})
QUAN_VUA = dict(K="Vua", Q="Hậu", R="Xe", B="Tượng", N="Mã")
SO = "không một hai ba bốn năm sáu bảy tám chín".split()


def doc_so(n):
    if n < 10: return SO[n]
    if n > 99: return str(n)
    c, d = divmod(n, 10); s = "mười" if c == 1 else SO[c] + " mươi"
    return s if not d else s + " " + ("mốt" if d == 1 and c > 1 else "lăm" if d == 5 else SO[d])


def cau_doc(s):
    """Câu đưa vào máy đọc: tên nước ngoài phiên âm, ô cờ vua đánh vần, số thành chữ. Phụ đề giữ chính tả gốc."""
    for k in sorted(PHIEN_AM, key=len, reverse=True): s = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", PHIEN_AM[k], s)
    s = re.sub(r"(?<!\w)([KQRBN])([a-h]?[1-8]?)(x?)([a-h][1-8])[+#]?(?!\w)", lambda m: f"{QUAN_VUA[m[1]]} {(' '.join(m[2]) + ' ') if m[2] else ''}{'bắt ' if m[3] else ''}{m[4]}", s)          # ký hiệu Nf3, Qxh7+
    s = re.sub(r"(?<=\d)\s?%", " phần trăm", s)
    chu = dict(a="a", b="bê", c="xê", d="đê", e="e", f="ép", g="gờ", h="hát")
    s = re.sub(r"\b([a-h])([1-8])\b", lambda m: f"{chu[m[1]]} {SO[int(m[2])]}", s)
    return re.sub(r"\d+", lambda m: doc_so(int(m[0])), s)


def doc_kich_ban(p):
    d = []
    for s in Path(p).read_text("utf-8").splitlines():
        if not s.strip() or s.startswith("#"): continue
        v, _, c = s.partition("|") if "|" in s else ("ke", "", s); v, c = v.strip() or "ke", c.strip()
        if v not in VAI: raise SystemExit(f"vai lạ: {v!r} (dùng {', '.join(VAI)})")
        if CAM.search(unicodedata.normalize("NFC", c).casefold()): raise SystemExit(f"lời có tên giọng, không thu: {c}")
        d.append((v, c))
    return d


def dut_duoi(x):
    """30 ms cuối còn to gần bằng thân câu thì chữ cuối bị đứt."""
    import numpy as np
    return float(np.sqrt((x[-int(.03 * SR):] ** 2).mean())) > .45 * float(np.sqrt((x ** 2).mean()))


def may_doc():
    for r in (GOC / "giong" / "model.sha256").read_text().splitlines():
        sha, f = r.split()
        if hashlib.sha256((GOC / f).read_bytes()).hexdigest() != sha: raise SystemExit(f"tệp mô hình sai: {f}")
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1")
    from vieneu.v3turbo import V3TurboVieNeuTTS
    from vieneu._v3_turbo_engine.onnx_runtime_lite import OnnxV3LiteEngine
    OnnxV3LiteEngine._fetch = staticmethod(lambda *a: KHO / "codec")
    return V3TurboVieNeuTTS(backbone_repo=str(KHO / "model"), onnx_dir=str(KHO / "model" / "onnx_int8"), threads=os.cpu_count() or 2)


def main(vao, ra):
    import numpy as np, soundfile as sf
    ra = Path(ra); ra.mkdir(parents=True, exist_ok=True); (KHO / "cau").mkdir(exist_ok=True); may = None; moc, day, t = [], [], 0.0
    for i, (vai, cau) in enumerate(doc_kich_ban(vao)):
        nhiet, toc = VAI[vai]; s = cau_doc(cau); goc = KHO / "cau" / (hashlib.sha256(f"{GIONG}|{nhiet}|{s}".encode()).hexdigest()[:24] + ".wav")
        if not goc.exists() or dut_duoi(sf.read(goc, dtype="float32")[0]):          # bản cất từ trước mà đứt đuôi thì thu lại
            may = may or may_doc()
            for lan in range(8):        # bỏ bản đọc lỗi: quá nhanh, quá chậm, im hoặc đứt chữ cuối (cùng thước đo với kiem._cut_duoi, để biên)
                np.random.seed(1307 + 3 * i + lan); x = np.asarray(may.infer(s, voice=GIONG, temperature=nhiet, denoise=False), dtype=np.float32).flatten()
                nhip = len(s.split()) / max(len(x) / SR, 1e-3)
                if 1.8 < nhip < 6.6 and np.isfinite(x).all() and np.abs(x).max() > .03 and not dut_duoi(x): break
            else: raise SystemExit(f"câu {i + 1} đọc không đạt ({nhip:.1f} từ/giây): {cau}")
            sf.write(goc, x, SR, subtype="PCM_16")
        tep = ra / f"{i + 1:03d}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", goc, "-af", f"atempo={toc}", "-ar", str(SR), "-ac", "1", tep], check=True)
        x = sf.read(tep, dtype="float32")[0]; n = np.zeros(int(NGHI[vai] * SR), dtype=np.float32); day += [x, n]
        moc.append(dict(vai=vai, loi=cau, dau=round(t, 3), cuoi=round(t + len(x) / SR, 3))); t += (len(x) + len(n)) / SR
        print(f"{i + 1:3d} {len(x) / SR:5.2f}s {cau}", flush=True)
    sf.write(ra.with_suffix(".wav"), np.concatenate(day), SR, subtype="PCM_16"); ra.with_suffix(".json").write_text(json.dumps(moc, ensure_ascii=False, indent=1), "utf-8")
    g = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)) % 1000:03d}"
    ra.with_suffix(".srt").write_text("\n".join(f"{i + 1}\n{g(m['dau'])} --> {g(m['cuoi'])}\n{m['loi']}\n" for i, m in enumerate(moc)), "utf-8"); print(f"tổng {t:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    main(*sys.argv[1:])
