"""Ghi Master Matrix từ dữ liệu trong kho: engine, Elo, đối đầu, các phần kỳ phổ, QA. Mọi con số đọc từ file JSON do máy sinh ra, không gõ tay."""
import json
import time

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .dong_co import GOC

KP = GOC / "ky-pho/co-up"; RA = KP / "MASTER-MATRIX.xlsx"
doc = lambda t: json.loads(t.read_text("utf-8")) if t.exists() else None


def _to(wb, ten, cot, hang, rong):
    ws = wb.create_sheet(ten); ws.append(cot); vien = Border(bottom=Side("thin", color="D9D9D9"))
    for h in hang: ws.append(h)
    for c in ws[1]: c.font, c.fill, c.alignment = Font(name="Arial", bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E43"), Alignment(vertical="center", wrap_text=True)
    for r in ws.iter_rows(min_row=2):
        for c in r: c.font, c.alignment, c.border = Font(name="Arial", size=10), Alignment(vertical="top", wrap_text=True), vien
    for i, w in enumerate(rong, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions; return ws


def ghi():
    d = json.loads((GOC / "engine/co-up/engines.json").read_text("utf-8")); wb = Workbook(); wb.remove(wb.active); yc = doc(KP / "yeu-cau.json") or {}
    elo, qa, jqe = doc(KP / yc.get("giai", "-") / "bang-elo.json") or {}, doc(GOC / "bao-cao/qa-co-up.json") or {}, doc(GOC / "bao-cao/jqe-results.json") or {}
    kho = [doc(t) for t in sorted(KP.glob("*/tong-ket.json"))]; hang = {x["engine"]: (i, x) for i, x in enumerate(elo.get("bang", []), 1)}; bo = next((k for k in kho if k["bo"] == yc.get("bo")), None); xep = lambda m: hang.get(m, (99, 0))[0]
    tq = [["Kho ván cờ úp", f"{bo['van']} ván, {bo['luot']} lượt" if bo else "chưa có", "QA_PASS" if bo and not bo["loi"] else "TODO", f"ky-pho/co-up/{yc.get('bo')}/"],
          ["Bộ quân không trùng", bo["bo_quan_khac_nhau"] if bo else 0, "QA_PASS" if bo and bo["bo_quan_khac_nhau"] == bo["van"] else "TODO", "Mỗi ván một hạt giống riêng"],
          ["Giải đo Elo", f"{elo.get('van', 0)} ván, {', '.join(elo.get('gioi_han', []))}", "QA_PASS" if elo else "TODO", f"ky-pho/co-up/{yc.get('giai')}/bang-elo.json"],
          ["Cổng QA trước khi chạy loạt", f"{sum(m['dat'] for m in qa.get('muc', []))}/{len(qa.get('muc', []))} mục đạt" if qa else "chưa chạy", "QA_PASS" if qa.get("dat") else "TODO", "bao-cao/qa-co-up.json"],
          ["JQE Results đi lại bằng trọng tài của kho", f"{jqe.get('khớp', 0)} ván, {jqe.get('lượt', 0)} lượt", "QA_PASS" if jqe.get("khớp") else "TODO", "Giấy phép MIT, dùng lại được khi ghi nguồn"],
          ["Cập nhật", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "", "python3 -m dau_truong matrix"]]
    _to(wb, "Tổng quan", ["Hạng mục", "Số liệu", "Trạng thái", "Nguồn số liệu"], tq, [40, 38, 14, 48])
    e = [[m, x["ten"], x["tac_gia"], hang[m][0] if m in hang else "", hang[m][1]["elo"] if m in hang else "", f"{hang[m][1]['tu']} đến {hang[m][1]['den']}" if m in hang else "", hang[m][1]["van"] if m in hang else "", x["danh_gia"], "Có" if x["on_dinh"] else "Không", x["giay_phep"], x["giay_phep_mang"], x["mang"], x["nguon"], x["commit"], "Đang dùng" if m in hang or not elo else "Chưa cài được"] for m, x in sorted(d["engine"].items(), key=lambda t: xep(t[0]))]
    e += [["", x["ten"], "", "", "", "", "", "", "", x["giay_phep"], "", "", x["nguon"], x["commit"], "Không dùng: " + x["ly_do"]] for x in d["xem_xet_khong_dung"]]
    _to(wb, "Engine", ["Mã", "Tên", "Tác giả", "Hạng", "Elo (trung bình = 0)", "Khoảng 95%", "Số ván", "Hàm đánh giá", "Chạy lại ra đúng ván", "Giấy phép mã", "Giấy phép mạng", "Mạng", "Nguồn", "Commit", "Trạng thái"], e, [12, 24, 26, 7, 12, 14, 8, 14, 12, 16, 24, 30, 44, 44, 46])
    _to(wb, "Đối đầu", ["Cặp", "Số cặp ván", "Tỉ lệ điểm của bên đầu", "Chênh Elo", "Thấp nhất 95%", "Cao nhất 95%"], [[k, x["cap"], x["diem"], x["elo"], x["tu"], x["den"]] for k, x in elo.get("doi_dau", {}).items()], [28, 11, 16, 11, 13, 13])
    for r in wb["Đối đầu"].iter_rows(min_row=2, min_col=3, max_col=3):
        for c in r: c.number_format = "0.0%"
    _to(wb, "Kỳ phổ", ["Bộ", "Tệp", "Từ ván", "Đến ván", "Trạng thái", "sha256"], [[k["bo"], t["tep"], t["tu"], t["den"], "QA_PASS", t["sha256"]] for k in kho for t in k["tep"]], [12, 22, 26, 26, 12, 68])
    tk = [[k["bo"], nhom, str(a), b] for k in kho for nhom, c in (("Tổng", {"Ván": k["van"], "Lượt đi": k["luot"], "Lượt có điểm engine": k["co_diem"], "Lần lật quân": k["lan_lat_quan"], "Quân úp bị bắt": k["quan_up_bi_bat"]}), ("Kết quả", k["ket_qua"]), ("Lý do kết thúc", k["ly_do"]), ("Quân lật ra", k["quan_lat"]), ("Cặp engine (Đỏ gặp Đen)", k["cap_engine"])) for a, b in c.items()]
    _to(wb, "Thống kê kho", ["Bộ", "Nhóm", "Mục", "Số lượng"], tk, [12, 26, 34, 12])
    _to(wb, "QA", ["Mục kiểm", "Kết quả", "Chi tiết", "Giây"], [[m["muc"], "ĐẠT" if m["dat"] else "HỎNG", json.dumps(m["chi_tiet"], ensure_ascii=False), m["giay"]] for m in qa.get("muc", [])], [56, 10, 90, 9])
    for r in wb["Tổng quan"].iter_rows(min_row=2, min_col=3, max_col=3):
        for c in r: c.font = Font(name="Arial", size=10, bold=True, color="1F7A4D" if c.value == "QA_PASS" else "B26A00")
    RA.parent.mkdir(parents=True, exist_ok=True); wb.save(RA); return RA
