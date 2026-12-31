# Định dạng vào ra và cách ghép xưởng

## Vào

JSON chung cho mọi môn:

```json
{"mon": "shogi", "id": "tran-1", "ben": ["Tùng", "Bách"], "giai": "Giải mùa xuân", "kq": "1-0", "nuoc": ["g3g4", "c7c6"]}
```

`mon`: co-tuong, co-up, co-vua, shogi, janggi, othello, co-vay. `nuoc` viết kiểu UCI của Fairy-Stockfish; cờ tướng ghi hàng 0 tới 9 thì thêm `"iccs": true`. `diem` (không bắt buộc): danh sách cửa thắng 0 tới 1 của bên đi trước, một số cho mỗi thế kể cả thế đầu.

## Ra

| Tệp | Dùng cho |
|---|---|
| `loi-binh.txt` | `vai\|câu`, đưa vào máy đọc |
| `ban-thao.txt` | `lượt\|loại\|vai\|câu`, để sửa tay rồi chạy `soan.py`. Loại: C chuyên môn, CK nước đi kể bằng giọng kiếm hiệp, K kiếm hiệp, X cảm xúc |
| `loi-binh.md` | Bản đọc, có giây, lượt, loại câu |
| `kich-ban.json` | Từng câu kèm lượt, vai, cường độ, nhãn, mốc giây |
| `phu-de.srt` | Phụ đề, mỗi cái tối đa hai dòng 42 ký tự |
| `timeline.json` | Cho máy dựng hình: mỗi cảnh có nước đi cần chạy, nhịp chạy quân, máy quay, tiếng động, nhạc |
| `chuong.txt` | Mốc hồi cho mô tả YouTube (video dài) |
| `phan-tich-N.json` | Dữ kiện từng nước |
| `qa.json` | Điểm và lý do trừ |
| `cotuong-script.txt`, `covua-script.json` | Bản cho hai xưởng cũ |

Một cảnh trong `timeline.json`:

```json
{"cau": 4, "dau": 9.85, "cuoi": 13.97, "luot": 10, "cuong_do": 3,
 "nuoc": [{"luot": 10, "m": "e6e5", "tu": "e6", "den": "e5", "lat": "Xe", "bat": null}], "nhip_nuoc": 0.9,
 "may_quay": {"kieu": "dung-hinh-roi-keo-ra", "ti_le": 1.25, "giay": 1.4, "o": "e5"},
 "tieng": [{"ten": "chieng", "luc": 10.35, "db": -12}], "nhac": "trống trận dồn"}
```

`nuoc` có thể gồm nhiều nước khi đoạn đó tua nhanh; `nhip_nuoc` là số giây cho mỗi nước. `may_quay.o` là ô cần nhắm, `tuong-truoc` hoặc `tuong-sau` nghĩa là Tướng của bên đi trước hoặc đi sau. Kiểu máy quay và tên tiếng động khai ở `assets/dao-dien.json`, sửa ở đó thì mọi tập đổi theo.

## Ghép xưởng

**kythu.** `python3 scripts/lam_tap.py ... --tieng` gọi `giong/doc.py`, rồi `dong_bo.py` thay mốc ước tính bằng mốc tiếng thật. Kênh không in phụ đề lên hình: nộp `phu-de.srt` riêng cho YouTube.

**cotuong-clip.** Chép `cotuong-script.txt` thành `data/script.txt` (mỗi dòng `lượt|câu`). Nhiều câu cùng lượt thì gộp bằng tay nếu bộ đọc của xưởng chỉ nhận một câu mỗi lượt.

**covua-clip.** `covua-script.json` dùng đúng khóa `lines`, `ply`, `anchor`, `beat`, `text` của `season0*/scripts/*.script.json`. `beat` là `tactical`, `story`, `epic`.

**Máy đọc tiếng Việt khác.** Lời không có ký hiệu lạ, không có số thập phân; phần trăm viết bằng chữ. Thu từng câu theo `loi-binh.txt`, ghi một file JSON `[{"dau": 0.0, "cuoi": 2.5}, ...]` đúng thứ tự, rồi chạy `dong_bo.py`. Đổi giọng thì đo lại `tu_moi_giay` và `nghi` trong `assets/dao-dien.json`: giọng nhanh chậm khác nhau là nguyên nhân chính làm sai thời lượng.
