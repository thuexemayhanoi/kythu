# Hướng dẫn cho agent làm việc trong kho kythu

Kênh Kỳ Thủ: cờ tướng, cờ úp, cờ vua, bình luận kiểu kiếm hiệp. Nói với chủ kênh bằng tiếng Việt, ngắn, nêu kết quả trước.

## Bản đồ

| Thư mục | Việc | Đọc trước |
|---|---|---|
| `dau_truong/` | Luật, trọng tài, engine, kỳ phổ, Elo, chạy loạt | `docs/LUAT-CO-UP.md` |
| `engine/co-up/` | Danh sách engine cờ úp đã ghim và bộ cài | `docs/GIAY-PHEP.md` |
| `ky-pho/co-up/` | Kho ván, bảng Elo, Master Matrix, `yeu-cau.json` | `docs/DINH-DANG-KY-PHO.md` |
| `skills/wuxia-chess-commentator/` | Viết lời bình | `SKILL.md` trong đó |
| `ban-co/`, `giong/`, `engine/`, `ky-pho/` | Hình, giọng, engine và kỳ phổ cờ tướng, cờ vua | `README.md` |

## Không được phá

1. Engine không bao giờ được thấy danh tính quân úp ngoài những gì bên đó được biết. Đổi `vi_tri()`, `fen()` hay `van.py` thì phải chạy lại test che giấu.
2. Không nhận nước sai luật, quân lật sai, hay ván không tái hiện được. Gặp thì ghi lỗi và dừng, không sửa bản ghi cho khớp.
3. Mỗi bên một tiến trình engine, mở mới cho từng ván.
4. Chưa qua cổng QA (ít nhất 100 ván) thì không chạy hàng loạt.
5. Không đưa vào Git: mã nguồn hay bản chạy của engine, mạng NNUE, giọng đọc, video.
6. Giữ giấy phép và nguồn của từng engine khi thêm, bớt.
7. Tên giọng đọc không được đọc lên hay hiện ra. Không tự đăng video.
8. Lời bình không mượn nhân vật, võ công của tác giả nào.

## Lệnh hay dùng

```sh
pip install -r dau_truong/requirements.txt
python3 engine/co-up/cai.py                      # cài engine cờ úp
python3 -m unittest discover -s tests            # kiểm luật, che giấu, định dạng
python3 -m dau_truong.qa --van 100               # cổng QA
python3 -m dau_truong kiem ky-pho/co-up/bo-1     # tái hiện cả kho
python3 -m dau_truong matrix                     # ghi lại Master Matrix
python3 skills/wuxia-chess-commentator/scripts/kiem_thu.py
```

Chạy loạt mới: sửa `ky-pho/co-up/yeu-cau.json` (đổi tên `bo` để không đè bộ cũ), commit, push. Luồng `co-up` tự chạy và tự commit kết quả.

## Trước khi báo xong

Chạy test, chạy QA, đọc số trong file kết quả rồi mới viết vào báo cáo. Số nào chưa đo thì nói là chưa đo.
