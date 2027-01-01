#!/usr/bin/env python3
"""Cổng nhắc máy: đếm những câu nhắc tới máy, AI, phần mềm hoặc công khai kết quả chấm của máy, rồi viết lại thành nhận định của người bình.

  python3 nhac_may.py loi-binh.txt --kieu dai        kiểm một tệp lời (mỗi dòng một câu) hoặc tệp .srt, thoát mã 1 nếu vượt mức

Máy là cố vấn phía sau, người bình mới là người nói. Phân tích bằng máy không giới hạn; nói ra là 'máy bảo thế' thì có giới hạn: phim dài tối đa 3 câu, Shorts tối đa 1, tốt nhất là 0.
Soi hai lớp: từ khóa (máy, AI, engine, phần mềm...) và ý (đọc phần trăm cửa thắng, đọc điểm, 'kết quả phân tích cho thấy', gọi máy bằng bí danh). Đổi từ đồng nghĩa không lách được.
Không tính: xác suất lật quân úp (đếm từ số quân chưa lộ, người ngồi ngoài tự tính được), máy quay, và phần chữ mô tả video."""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

GIOI_HAN = {"shorts": 1, "dai": 3}; NEN = {"shorts": 0, "dai": 2}
_SO = r"(?:\d+(?:[.,]\d+)?|(?:không|một|hai|ba|bốn|tư|năm|lăm|sáu|bảy|tám|chín|mười|mươi|mốt|trăm|rưỡi|phẩy)(?:\s+(?:không|một|hai|ba|bốn|tư|năm|lăm|sáu|bảy|tám|chín|mười|mươi|mốt|trăm|linh|lẻ|rưỡi|phẩy))*)"
_CUA = r"(?:cửa|cơ hội|khả năng|xác suất|tỉ lệ|tỷ lệ|phần)\s+(?:thắng|sống|thua|hòa|sống sót|chiến thắng)"
TU_KHOA = [(r"(?<!xe )(?<!nhà )\bmáy\b(?! (?:quay|bay|ảnh|chiếu|nổ|lạnh|khâu|cày)\b)", "máy"), (r"\bengine\b|\bstock ?fish\b|\bpika ?fish\b|\bfairy\b|\bmask ?fish\b|\bjqe\b|\beleeye\b|\belephant ?eye\b|\balpha ?zero\b|\bkata ?go\b|\bduffish\b|\bcờ nhân tạo\b", "tên engine"),
           (r"trí (?:tuệ|khôn|thông minh) nhân tạo|phần mềm|thuật toán|\brobot\b|rô[- ]?bốt|vi xử lý|mạng nơ[- ]?ron|siêu vi tính|vi tính|chương trình (?:cờ|chấm|tính|phân tích|đánh cờ)|hệ thống (?:chấm|đánh giá|phân tích|tính toán)|công cụ (?:chấm|đánh giá|phân tích|tính toán)|trợ lý (?:ảo|số|cờ)|cơ sở dữ liệu", "phần mềm, AI")]
Y = [(rf"{_CUA}[^.!?;]{{0,40}}?{_SO}\s*(?:phần trăm|%)|{_SO}\s*(?:phần trăm|%)[^.!?;]{{0,24}}?{_CUA}|{_CUA}[^.!?;]{{0,30}}\btừ {_SO}\b[^.!?;]{{0,20}}\b(?:xuống|còn|lên|sang|thành|tới)", "đọc phần trăm cửa thắng"),
     (rf"\b(?:hơn|kém|cộng|trừ|dẫn|lợi|thiệt|chấm|cho)\b[^.!?;]{{0,24}}{_SO}\s+điểm\b(?! (?:yếu|mạnh|tựa|hở|tử|nhấn|sáng|đen|chết|nóng|cao))|\b(?:cộng|trừ|dương|âm) {_SO}(?: phẩy {_SO})?\b(?=[^.!?;]{{0,16}}(?:điểm|cho|nghiêng|đỏ|đen|trắng))|\bđiểm (?:số|máy)\b|bảng điểm|thang điểm|thanh (?:cân|thế trận|đánh giá)|con số trên bảng", "đọc điểm chấm"),
     (r"(?:kết quả|số liệu|dữ liệu|phép tính|tính toán|con số|bản phân tích|phân tích sâu|phân tích kỹ)\s+(?:(?:phân tích|tính toán|chấm|đánh giá|này|đó|ấy)\s+)*(?:cho thấy|cho biết|chỉ ra|nói rằng|khẳng định|báo|xác nhận)|(?:theo|dựa (?:trên|vào)) (?:kết quả|bảng|bản|số liệu|dữ liệu|phép) (?:phân tích|tính|chấm|đánh giá)|theo (?:phân tích|tính toán|đánh giá)(?! của (?:tôi|mình|ta|hồng|hắc|bạch))\b|được (?:chấm|đánh giá|xếp) (?:là )?(?:cao nhất|số một|hạng nhất|tốt nhất|ngang nhau)", "trích kết quả phân tích"),
     (rf"\b(?:ở )?độ sâu {_SO}|sâu {_SO} (?:nước|lớp|tầng)|{_SO} (?:triệu|nghìn|ngàn|tỉ|tỷ) (?:nút|thế cờ|biến|phương án)", "khoe độ sâu tính toán"),
     (r"(?:quân sư|cố vấn|bộ óc|bộ não|cái đầu|ông thầy|người thầy|vị thầy|cao nhân|kẻ|nhà thông thái|con mắt|thần nhãn|trọng tài)\s+(?:\w+\s+){0,2}?(?:vô hình|sau màn|giấu mặt|không mặt|không tên|bằng thép|bằng sắt|thép|sắt|điện tử|kỹ thuật số|không biết mệt|không cảm xúc|lạnh như thép|nhân tạo|silicon)|\b(?:cỗ|con|khối) (?:sắt|thép|silicon)\b", "gọi máy bằng bí danh")]
_TK = [(re.compile(p), t) for p, t in TU_KHOA]; _Y = [(re.compile(p), t) for p, t in Y]; _AI = re.compile(r"(?<![\w.])(?:AI|A\.I\.?)(?![\w])")
LAT = re.compile(r"\blật\b|\búp\b|\bnắp\b|\bngửa\b|chưa lộ|bể quân|cửa (?:ra|gặp)|ra (?:được )?(?:xe|pháo|mã|tốt|sĩ|tượng)|gặp (?:xe|pháo|mã|tốt|sĩ|tượng|đúng|quân)|mở mặt|lộ diện|gọi dậy")
_PT = re.compile(rf"{_SO}\s*(?:phần trăm|%)")


def soi(cau):
    """Trả (loại, cụm chữ) nếu câu nhắc máy hoặc công khai kết quả máy, None nếu sạch."""
    g = unicodedata.normalize("NFC", cau).replace("^", ""); s = g.casefold()
    if m := _AI.search(g): return "phần mềm, AI", m[0]
    for p, t in _TK + _Y:
        if m := p.search(s): return t, m[0].strip()
    if (m := _PT.search(s)) and not LAT.search(s): return "đọc phần trăm cửa thắng", m[0]          # phần trăm không đi với chuyện lật quân thì chỉ có thể là số của máy
    return None


def dem(cac): return [(i, c, r) for i, c in enumerate(cac) if (r := soi(c))]


def cau_tu_srt(s):
    """Ghép phụ đề lại thành câu trọn, để câu bị cắt làm hai phụ đề không lọt."""
    chu = " ".join(d.strip() for k in re.split(r"\n\s*\n", s.replace("\r", "").strip()) for d in k.split("\n") if d.strip() and "-->" not in d and not d.strip().isdigit()); return [x.strip() for x in re.split(r"(?<=[.!?…])\s+", chu) if x.strip()]


def cong(cac, kieu):
    """kieu: 'shorts' hoặc 'dai'. Trả phiếu kiểm: dat, số câu, giới hạn, từng câu phạm."""
    d = dem(cac); return {"dat": len(d) <= GIOI_HAN[kieu], "so_doan": len(d), "gioi_han": GIOI_HAN[kieu], "nen_duoi": NEN[kieu], "kieu": kieu, "doan": [{"thu": i + 1, "loai": r[0], "cum": r[1], "cau": c} for i, c, r in d]}


# --- viết lại ---
_BO_DAU = [(re.compile(p, re.I), t) for p, t in (
    (r"^(?:theo|dựa theo)\s+(?:kết quả\s+|phân tích\s+|đánh giá\s+|tính toán\s+)*(?:của\s+)?(?:máy(?: tính)?|engine|stockfish|phần mềm|AI|trí tuệ nhân tạo)(?:\s+(?:tính|chấm|đánh giá|phân tích|thì))*\s*[,:]?\s*", ""),
    (r"^(?:máy(?: tính)?|engine|stockfish|phần mềm|AI|trí tuệ nhân tạo)\s+(?:cũng\s+|vẫn\s+)?(?:cho rằng|nhận định|đánh giá|nói|thấy|khẳng định|chỉ ra|báo)(?:\s+rằng|\s+là)?\s*[,:]?\s*", ""),
    (r",?\s*theo (?:máy(?: tính)?|engine|phần mềm|AI)(?=[,.!?]|$)", ""))]


def bo_loi_dan(cau):
    """Bỏ phần 'theo máy', 'máy cho rằng' mà giữ nguyên ý cờ. Chỉ dùng khi phần còn lại đứng được một mình và đã sạch."""
    s = cau.replace("^", "") if "^" not in cau else cau
    for p, t in _BO_DAU: s = p.sub(t, s).strip()
    if s != cau and len(s.split()) >= 5 and not soi(s): return s[0].upper() + s[1:]
    return None


def viet_lai(cau, du_phong=()):
    """Viết lại một câu phạm. du_phong: các câu nhận định dựng sẵn từ dữ kiện đã kiểm của đúng nước ấy (xem chuyen_gia.py); lấy câu sạch đầu tiên."""
    if (s := bo_loi_dan(cau)): return s
    return next((x for x in du_phong if x and not soi(x)), None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("tep"); p.add_argument("--kieu", choices=list(GIOI_HAN), default="dai"); a = p.parse_args(); s = Path(a.tep).read_text("utf-8")
    cac = cau_tu_srt(s) if a.tep.endswith(".srt") else [(x.split("|")[-2] if x.count("|") >= 4 else x.split("|")[-1]).strip() for x in s.splitlines() if x.strip() and x[0] not in "#@"]; r = cong(cac, a.kieu)
    print(f"{'ĐẠT' if r['dat'] else 'FAIL'}: {r['so_doan']} câu nhắc máy, mức cho phép {r['gioi_han']}"); [print(f"  câu {d['thu']} [{d['loai']}: {d['cum']}] {d['cau']}") for d in r["doan"]]; sys.exit(not r["dat"])
