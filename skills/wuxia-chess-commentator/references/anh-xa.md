# Ánh xạ thế cờ sang võ học

## Tám ánh xạ gốc

| Thế cờ | Võ học | Thế trận trong kho | Nhãn máy |
|---|---|---|---|
| Khai cuộc | Bày binh bố trận | `khai`, `trien` | `khai`, `di` |
| Thí quân | Xả thân phá trận | `thi` | `thi` |
| Đòn phối hợp, đổi quân | Liên hoàn tuyệt kỹ | `hop` | `doi` |
| Chiếu | Sát chiêu | `chieu`, `het` | `chieu`, `het` |
| Phản công | Nghịch chuyển càn khôn | `phan` | `phan`, `ngoat` |
| Phòng thủ, gỡ chiếu | Hộ thể chân khí | `thu` | `thoat` |
| Tàn cuộc | Quyết chiến sinh tử | `tan` | hồi `tan` |
| Lật được quân mạnh | Tuyệt học xuất thế | `manh` | `lat-manh` |

Thêm: bắt quân là đoạt binh khí (`bat`), giữ thế chủ động là áp trận (`tien`), sai lầm là tẩu khí (`sai`), gài bẫy là phục kích (`bay`), thế giằng co là ngang sức (`hoa`).

## Nhãn được gắn khi nào

p0, p1 là cửa thắng của bên đi trước và sau nước đó, theo engine.

| Nhãn | Điều kiện |
|---|---|
| `het` | Trọng tài xử chiếu bí |
| `chieu` | Đối phương bị chiếu sau nước đi |
| `sai` | Có engine chấm độc lập, không phải nước lật quân, khác nước máy chọn, p1 thấp hơn p0 từ 12 điểm phần trăm |
| `thi` | Đi đúng nước máy chọn, quân vừa đi hoặc quân khác bị bắt, lỗ ít nhất 2 tới 3 điểm quân, không bắt lại được ngay tại ô đó, mà p1 vẫn từ 45 phần trăm và không tụt |
| `bay` | Đối phương vừa bắt quân và nước đó là `sai`, bên đi đáp đúng nước máy chọn |
| `phan` | Đối phương đang có từ 60 phần trăm thì đi `sai`, bên đi đáp trả và có từ 50 phần trăm |
| `ngoat` | Cú đổi cửa thắng lớn nhất ván (từ 15 điểm), và từ đó tới cuối ván cán cân không quay lại. Mỗi ván nhiều nhất một |
| `hay` | Trùng nước máy chọn, có nhiều lựa chọn, và là nước bắt, chiếu hoặc dọa |
| `lat-manh` | Cờ úp: lật ra Xe, Pháo, Mã với xác suất tối đa 20 phần trăm |
| `lat-yeu` | Cờ úp: lật ra Tốt, Sĩ, Tượng |
| `bat-up` | Bắt quân còn úp |
| `doi` | Bắt quân rồi bị bắt lại ngay tại ô đó |
| `doa` | Quân vừa đi nhắm được quân giá trị hơn, hoặc quân không ai giữ |
| `thoat` | Đang bị chiếu và gỡ được |
| `vot`, `sut` | Không có engine độc lập nhưng điểm đi kèm kỳ phổ đổi từ 15 điểm |
| `bat-lon` | Cờ vây: một nước bắt từ 4 quân |

Nhóm tình huống cũng có điều kiện: `phuc-kich` chỉ đi với `bay`, `phan-cong` với `phan`, `thoat-hiem` khi gỡ chiếu mà chỉ còn tối đa 2 cách, `cao-trao` với thí quân và chiếu ở cuối ván.

## Thêm một môn cờ

1. Môn có trong Fairy-Stockfish: thêm tên vào `BIEN_THE` (`dau_truong/fairy.py`), thêm tên quân, giá quân, tên hai bên vào `QUAN`, `GIA`, `PHE` (`scripts/phan_tich.py`), thêm một câu `luat-<môn>` vào `kho/noi.txt`.
2. Môn khác: viết một lớp có các hàm như `BanVay` (`hop_le`, `di`, `ten`, `dem`, `doa`, `bien`, `bi_chieu`).
3. Chạy `scripts/kiem_thu.py` và làm thử ít nhất 5 ván.
