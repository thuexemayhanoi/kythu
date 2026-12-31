# Báo cáo QA

File này do `python3 -m dau_truong bao-cao` ghi ra từ số liệu trong kho. Muốn đổi số thì chạy lại, đừng sửa tay.

## Kho ván cờ úp

Chưa có. Kho được luồng Actions `co-up` tự ghi khi chạy xong.

## Sức mạnh engine

Chưa có.

## Cổng QA trước khi chạy loạt

Đạt, chạy lúc 2026-12-31 17:37 UTC trên x86_64, Python 3.13.18.

| Mục | Kết quả | Số liệu |
|---|---|---|
| 100 ván engine thật, mọi nước đúng luật | Đạt | van: 100; luot: 6593; sai_luat: 0; giay_moi_van: 0.54 |
| Tái hiện từng ván từ hạt giống: nước, quân lật, xác suất, kết quả | Đạt | van: 100; loi: 0 |
| Trọng tài C++ độc lập (jqe, MIT) xử lại, so ở mọi lượt | Đạt | van: 100; luot: 6593; lech: 0 |
| Hai trọng tài đấu ván ngẫu nhiên nhiều thế lặp, chiếu dai | Đạt | van: 200; luot: 40971; lech: 0 |
| Chạy lại engine ra đúng ván đã ghi | Đạt | van: 6; ghi_chu: cùng hạt, cùng số nút thì ra đúng ván cũ |
| Ngắt giữa chừng rồi chạy tiếp từ điểm dừng | Đạt | cat_o_van: 15; noi_lai_du: 40 |
| Xuất rồi nhập lại JSON, PGN, WXF không mất gì | Đạt | van: 30 |

## Đối chiếu với JQE Results

Chưa chạy.

## Skill wuxia-chess-commentator

Kho câu đủ số: chieu-thuc 300, giao-dau 100, tinh-huong 100, mau-cau 200, mo-ket 50, mau-kiem 50. Bộ chấm bắt được 5/5 loại lỗi cài sẵn.

Viết thử 48 Shorts từ ván thật (co-tuong 14, co-vua 20, co-up 14): 48 đạt. Trung bình chuyên môn 9.96, kể chuyện 9.77, kịch tính 9.94; trùng cao nhất giữa hai tập 25 phần trăm.

Điểm này do script chấm theo quy tắc trong `references/qa.md`, không phải do người nghe chấm.

## Giới hạn đã biết

- Chưa tìm thấy luật cờ úp chính thức ở Việt Nam. Hồ sơ `viet-nam` gom từ thông lệ, ghi nguồn ở `docs/LUAT-CO-UP.md`.
- Ba engine họ Pikafish cũ không cho ra cùng một ván khi chạy lại, nên chỉ dùng để đo Elo, không dùng sinh kho.
- Điểm và xác suất thắng là ước lượng của engine đang đi, chưa phải chân lý. Muốn bình một ván thì phân tích lại bằng nhiều nút hơn.
- Cờ vây: skill đọc được SGF nhưng cần file điểm từ KataGo mới nhận ra bước ngoặt; đấu trường chưa nối engine cờ vây.
- Shogi, Janggi, Othello mới thử mỗi môn một ván máy đấu máy.
