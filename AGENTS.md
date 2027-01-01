# Hướng dẫn cho agent làm việc trong kho kythu

Kênh Đế Chế Cờ (@dechecocacloai): cờ tướng, cờ úp, cờ vua, bình luận kiểu kiếm hiệp. Nói với chủ kênh bằng tiếng Việt, ngắn, nêu kết quả trước.

## Bản đồ

| Thư mục | Việc | Đọc trước |
|---|---|---|
| `studio/` | Làm video: hình, chuyển động, giọng, âm thanh, QA, loạt | `docs/STUDIO.md` |
| `kenh/` | Bảng clip của kênh, lệnh kênh, bảng gốc hai kênh cũ | `docs/LENH-KENH.md` |
| `dau_truong/` | Luật, trọng tài, engine, kỳ phổ, Elo, chạy loạt | `docs/LUAT-CO-UP.md` |
| `engine/co-up/` | Danh sách engine cờ úp đã ghim và bộ cài | `docs/GIAY-PHEP.md` |
| `ky-pho/co-up/` | Kho ván, bảng Elo, Master Matrix, `yeu-cau.json` | `docs/DINH-DANG-KY-PHO.md` |
| `skills/binh-co-tuong-co-up/` | Viết kịch bản cờ tướng, cờ úp: chọn chuyện, kết cấu, giọng, sổ quân úp | `SKILL.md` trong đó |
| `skills/wuxia-chess-commentator/` | Dữ kiện máy, lời nháp, chấm QA cho mọi môn | `SKILL.md` trong đó |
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
9. Phong cách hình đã chốt ở `ban-co/anh/`: bàn, quân, màu, bố cục. Muốn đổi phải hỏi chủ kênh.
10. Video chỉ là PASS khi đã dựng thật và có phiếu duyệt hình trong `studio/duyet/` khớp dấu vân tay timeline. Máy chấm xong mà chưa ai xem thì gọi là CHỜ DUYỆT HÌNH. Người duyệt là agent thì ghi rõ là agent.
11. Sửa phép đo trong `studio/kiem.py` thì phải kèm test cài lỗi cố ý để chứng minh phép đo còn bắt được lỗi.
12. Quân cờ úp chưa lật thì ăn quân bằng tiếng và hiệu ứng chung (`an-co-tuong-X`, `don-X`). Không đặt tiếng riêng của quân trước lúc lật.
13. Thế cờ và biến lý thuyết trong `ky-pho/the/` không phải ván đấu thật, lời và mô tả phải nói rõ. Ván có cờ `tam_giu` thì để lại tới khi chủ kênh quyết.
14. Ván có kỳ thủ dính án kỷ luật: nhắc một câu bối cảnh, không nói ván dàn xếp.
15. Shorts không có intro. Chỉ phim dài khổ ngang mới gắn.

## Lệnh hay dùng

```sh
pip install -r dau_truong/requirements.txt
python3 engine/co-up/cai.py                      # cài engine cờ úp
python3 tests/chay.py                            # toàn bộ test, ghi bao-cao/test-studio.json
python3 -m studio kenh                           # kênh tới đâu, clip nào làm tiếp
python3 -m studio kenh lam KV007                 # làm một clip theo bảng kênh
python3 -m studio lam --van TH02 --kho ngang     # làm một video từ mã trận
python3 -m studio don && python3 -m studio intro # clip mẫu đòn ăn quân, intro ba môn
python3 -m studio cong --van 100                 # cổng QA của studio
python3 -m studio tai-san && python3 -m studio bao-cao    # ghi lại Master Matrix và báo cáo
python3 -m dau_truong.qa --van 100               # cổng QA
python3 -m dau_truong kiem ky-pho/co-up/bo-1     # tái hiện cả kho
python3 -m dau_truong matrix                     # ghi lại Master Matrix
python3 skills/wuxia-chess-commentator/scripts/kiem_thu.py
python3 skills/binh-co-tuong-co-up/scripts/soat_loi.py studio/kich-ban/KU030.txt    # soát giọng kịch bản
python3 skills/binh-co-tuong-co-up/scripts/so_quan.py KU030 --tu 33        # cờ úp: đếm quân chưa lộ
```

Chạy loạt mới: sửa `ky-pho/co-up/yeu-cau.json` (đổi tên `bo` để không đè bộ cũ), commit, push. Luồng `co-up` tự chạy và tự commit kết quả.

Làm video trên GitHub: sửa `studio/yeu-cau.json` rồi push, luồng `san-xuat` tự chạy, video nằm ở Artifacts.

## Trước khi báo xong

Chạy test, chạy QA, đọc số trong file kết quả rồi mới viết vào báo cáo. Số nào chưa đo thì nói là chưa đo.
