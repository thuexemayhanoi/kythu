# Báo cáo QA

File này do `python3 -m dau_truong bao-cao` ghi ra từ số liệu trong kho. Muốn đổi số thì chạy lại, đừng sửa tay.

## Kho ván cờ úp

**10.000 ván, 809.998 lượt, 10.000 bộ quân khác nhau, 0 lỗi.** Mỗi ván được đi lại từ hạt giống trước khi ghi vào kho.

| Mục | Số lượng |
|---|---|
| Đỏ thắng | 5.341 |
| Đen thắng | 4.361 |
| Hòa | 298 |
| Kết thúc vì chiếu bí | 8.790 |
| Kết thúc vì hết nước đi | 465 |
| Kết thúc vì chiếu dai | 445 |
| Kết thúc vì lặp thế ba lần | 258 |
| Kết thúc vì 120 lượt không bắt quân | 40 |
| Kết thúc vì đuổi dai | 2 |
| Lần lật quân | 228.248 |
| Quân úp bị bắt | 41.565 |
| Lượt có điểm engine | 804.085 |

Mỗi nước engine được 50000 nút. Cặp đấu: abjchess gặp abjchess 1111, abjchess gặp jqe 1111, abjchess gặp maskfish 1111, jqe gặp abjchess 1111, jqe gặp jqe 1112, jqe gặp maskfish 1111, maskfish gặp abjchess 1111, maskfish gặp jqe 1111, maskfish gặp maskfish 1111.

## Sức mạnh engine

Vòng tròn 4.200 ván, 100 mili giây mỗi nước, một luồng, mỗi bộ quân hai ván đổi màu. Elo lấy trung bình cả bảng bằng 0.

| Hạng | Engine | Elo | Khoảng 95% | Ván |
|---|---|---|---|---|
| 1 | Maskfish | 315 | 291 đến 341 | 1.200 |
| 2 | AB-JChess | 297 | 269 đến 317 | 1.200 |
| 3 | jqe | 233 | 209 đến 256 | 1.200 |
| 4 | Pikafish jieqi_old | -80 | -103 đến -59 | 1.200 |
| 5 | Mistboard PikaJieQi | -82 | -104 đến -59 | 1.200 |
| 6 | PikaJieQi Enhanced | -83 | -106 đến -59 | 1.200 |
| 7 | Musesfish | -600 | -657 đến -561 | 1.200 |

Đối đầu trực tiếp nằm trong Master Matrix. Musesfish viết bằng Python nên thiệt thòi khi tính theo giờ. Thứ hạng này chỉ đúng với mức giờ ngắn; giờ dài có thể khác.

## Cổng QA trước khi chạy loạt

Đạt, chạy lúc 2026-12-31 18:08 UTC trên x86_64, Python 3.13.18.

| Mục | Kết quả | Số liệu |
|---|---|---|
| 200 ván engine thật, mọi nước đúng luật | Đạt | van: 200; luot: 12997; sai_luat: 0; giay_moi_van: 0.32 |
| Tái hiện từng ván từ hạt giống: nước, quân lật, xác suất, kết quả | Đạt | van: 200; loi: 0 |
| Trọng tài C++ độc lập (jqe, MIT) xử lại, so ở mọi lượt | Đạt | van: 200; luot: 12997; lech: 0 |
| Hai trọng tài đấu ván ngẫu nhiên nhiều thế lặp, chiếu dai | Đạt | van: 200; luot: 40971; lech: 0 |
| Chạy lại engine ra đúng ván đã ghi | Đạt | van: 8; ghi_chu: cùng hạt, cùng số nút thì ra đúng ván cũ |
| Ngắt giữa chừng rồi chạy tiếp từ điểm dừng | Đạt | cat_o_van: 15; noi_lai_du: 40 |
| Xuất rồi nhập lại JSON, PGN, WXF không mất gì | Đạt | van: 30 |

## Đối chiếu với JQE Results

14.100 ván thật (1.042.059 lượt) của jqe được trọng tài của kho đi lại, khớp toàn bộ nước đi, quân lật, quân bị bắt và kết quả.

## Skill wuxia-chess-commentator

Kho câu đủ số: chieu-thuc 300, giao-dau 100, tinh-huong 100, mau-cau 200, mo-ket 50, mau-kiem 50. Bộ chấm bắt được 5/5 loại lỗi cài sẵn.

Viết thử 48 Shorts từ ván thật (co-tuong 14, co-vua 20, co-up 14): 48 đạt. Trung bình chuyên môn 9.96, kể chuyện 9.77, kịch tính 9.94; trùng cao nhất giữa hai tập 25 phần trăm.

Điểm này do script chấm theo quy tắc trong `references/qa.md`, không phải do người nghe chấm.

## Giới hạn đã biết

- Chưa tìm thấy luật cờ úp chính thức ở Việt Nam. Hồ sơ `viet-nam` gom từ thông lệ, ghi nguồn ở `docs/LUAT-CO-UP.md`.
- Ba engine họ Pikafish cũ không cho ra cùng một ván khi chạy lại, nên chỉ dùng để đo Elo, không dùng sinh kho.
- Xác suất thắng (`p`) đổi từ điểm engine theo thang riêng từng engine, khớp từ kết quả giải. Đó vẫn là ước lượng của engine đang đi. Muốn bình một ván thì phân tích lại bằng nhiều nút hơn.
- Cờ vây: skill đọc được SGF nhưng cần file điểm từ KataGo mới nhận ra bước ngoặt; đấu trường chưa nối engine cờ vây.
- Shogi, Janggi, Othello mới thử mỗi môn một ván máy đấu máy.
