# Báo cáo QA của KỲ THỦ STUDIO

File này do `python3 -m studio bao-cao` ghi ra từ số đo trong `bao-cao/`. Muốn đổi số thì đo lại, đừng sửa tay.

## Video mẫu và clip kênh

| Video | Trạng thái | Điểm | Dài | Dung lượng | Độ to | Đỉnh thật |
|---|---|---|---|---|---|---|
| Cờ vua, dọc (`AMS1889_LASBAU_shorts-50-59_doc`) | PASS | 97.5 | 58.4 giây | 12.9 MB | -14.0 LUFS | -1.6 dBTP |
| Cờ vua, ngang (`AMS1889_LASBAU_shorts-50-59_ngang`) | PASS | 98.5 | 58.4 giây | 12.0 MB | -14.0 LUFS | -1.6 dBTP |
| Cờ tướng, dọc (`KT003_shorts-30-45_doc`) | PASS | 95.9 | 39.2 giây | 10.0 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ tướng, dọc (`KT029_shorts-30-45_doc`) | PASS | 95.3 | 30.8 giây | 10.0 MB | -14.2 LUFS | -1.6 dBTP |
| Cờ tướng, ngang (`KT029_shorts-30-45_ngang`) | PASS | 96.3 | 30.8 giây | 10.4 MB | -14.2 LUFS | -1.6 dBTP |
| Cờ úp, dọc (`KU001_shorts-50-59_doc`) | PASS | 96 | 51.6 giây | 17.5 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ úp, dọc (`KU021_shorts-30-45_doc`) | PASS | 95.2 | 31.0 giây | 10.6 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ úp, ngang (`KU021_shorts-30-45_ngang`) | PASS | 96.2 | 31.0 giây | 11.0 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ vua, dọc (`KV002_shorts-30-45_doc`) | PASS | 95.9 | 33.9 giây | 8.3 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ vua, dọc (`KV014_shorts-30-45_doc`) | PASS | 95.6 | 30.2 giây | 7.3 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ vua, ngang (`KV014_shorts-30-45_ngang`) | PASS | 96.6 | 30.2 giây | 6.9 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ tướng, dọc (`TH02_shorts-50-59_doc`) | PASS | 97.2 | 56.5 giây | 18.2 MB | -14.2 LUFS | -1.6 dBTP |
| Cờ tướng, ngang (`TH02_shorts-50-59_ngang`) | PASS | 98.2 | 56.5 giây | 18.7 MB | -14.2 LUFS | -1.6 dBTP |
| Cờ úp, dọc (`UP504_shorts-50-59_doc`) | PASS | 97.5 | 57.1 giây | 17.5 MB | -14.1 LUFS | -1.6 dBTP |
| Cờ úp, ngang (`UP504_shorts-50-59_ngang`) | PASS | 98.5 | 57.1 giây | 18.1 MB | -14.1 LUFS | -1.6 dBTP |

Từng mục:

| Mục | Cờ vua dọc | Cờ vua ngang | Cờ tướng dọc | Cờ tướng dọc | Cờ tướng ngang | Cờ úp dọc | Cờ úp dọc | Cờ úp ngang | Cờ vua dọc | Cờ vua dọc | Cờ vua ngang | Cờ tướng dọc | Cờ tướng ngang | Cờ úp dọc | Cờ úp ngang |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Đúng luật và trạng thái bàn cờ | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| Thiết kế bàn và quân | 13.5/15 | 14.5/15 | 13.5/15 | 13.5/15 | 14.5/15 | 13.5/15 | 13.5/15 | 14.5/15 | 13.5/15 | 13.5/15 | 14.5/15 | 13.5/15 | 14.5/15 | 13.5/15 | 14.5/15 |
| Chuyển động | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 | 11.5/12 |
| Camera và hiệu ứng | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 | 7.5/8 |
| Phân tích chiến thuật | 10/10 | 10/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 10/10 | 10/10 | 10/10 | 10/10 |
| Lời bình | 10/10 | 10/10 | 9.4/10 | 8.8/10 | 8.8/10 | 9.6/10 | 8.7/10 | 8.7/10 | 9.4/10 | 9.1/10 | 9.1/10 | 9.7/10 | 9.7/10 | 10/10 | 10/10 |
| Giọng đọc | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |
| Đồng bộ hình tiếng | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 | 7/7 |
| Âm thanh | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Kỹ thuật xuất video | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |

Mất điểm ở đâu, tính cả phần chấm bằng mắt:

| Video | Máy đo | Thiết kế | Chuyển động | Hiệu ứng |
|---|---|---|---|---|
| Cờ vua dọc | không mất | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ vua ngang | không mất | 5.5/6 | 3.5/4 | 2.5/3 |
| Cờ tướng dọc | Mức phân tích: 2/3, standard; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.7/3, 9/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ tướng dọc | Mức phân tích: 2/3, standard; Đúng chuyên môn, không bịa nước: 3.6/4, 9/10, thước máy của skill; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.46/3, 8.2/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ tướng ngang | Mức phân tích: 2/3, standard; Đúng chuyên môn, không bịa nước: 3.6/4, 9/10, thước máy của skill; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.46/3, 8.2/10, thước máy của skill | 5.5/6 | 3.5/4 | 2.5/3 |
| Cờ úp dọc | Mức phân tích: 2/3, standard; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.85/3, 9.5/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ úp dọc | Mức phân tích: 2/3, standard; Đúng chuyên môn, không bịa nước: 3.2/4, 8/10, thước máy của skill; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.76/3, 9.2/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ úp ngang | Mức phân tích: 2/3, standard; Đúng chuyên môn, không bịa nước: 3.2/4, 8/10, thước máy của skill; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.76/3, 9.2/10, thước máy của skill | 5.5/6 | 3.5/4 | 2.5/3 |
| Cờ vua dọc | Mức phân tích: 2/3, standard; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.7/3, 9/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ vua dọc | Mức phân tích: 2/3, standard; Đúng chuyên môn, không bịa nước: 3.6/4, 9/10, thước máy của skill; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.76/3, 9.2/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ vua ngang | Mức phân tích: 2/3, standard; Đúng chuyên môn, không bịa nước: 3.6/4, 9/10, thước máy của skill; Kể chuyện: 2.7/3, 9/10, thước máy của skill; Kịch tính bám diễn biến: 2.76/3, 9.2/10, thước máy của skill | 5.5/6 | 3.5/4 | 2.5/3 |
| Cờ tướng dọc | Kể chuyện: 2.7/3, 9/10, thước máy của skill | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ tướng ngang | Kể chuyện: 2.7/3, 9/10, thước máy của skill | 5.5/6 | 3.5/4 | 2.5/3 |
| Cờ úp dọc | không mất | 4.5/6 | 3.5/4 | 2.5/3 |
| Cờ úp ngang | không mất | 5.5/6 | 3.5/4 | 2.5/3 |

Người duyệt ghi:


87 điểm do máy đo trên `video.mp4`. 13 điểm nhìn bằng mắt lấy từ phiếu trong `studio/duyet/`, người duyệt ghi trong phiếu: Claude, máy xem khung hình, chưa có người xem.

## Test

144/144 test đạt. Bộ kiểm của skill bình luận: đạt.

## Cổng QA trước khi chạy loạt

| Môn | Ván đi lại | Nước | Lỗi |
|---|---|---|---|
| Cờ vua | 174, 174 ván khác nhau | 15.669 | 0 |
| Cờ tướng | 147, 147 ván khác nhau | 13.989 | 0 |
| Cờ úp | 100, sinh ngẫu nhiên | 8.681 | 0 |

## Tài sản

146/146 tài sản đạt mọi phép thử. Mỗi tài sản được vẽ hoặc phát thử thật. Danh sách: `studio/master-matrix/MASTER-MATRIX.xlsx`.

| Nhóm | Số lượng | Đạt |
|---|---|---|
| Bàn cờ | 9 | 9 |
| Nền | 6 | 6 |
| Quân cờ | 26 | 26 |
| Quân úp | 2 | 2 |
| Khung | 3 | 3 |
| Font chữ | 4 | 4 |
| Mũi tên | 5 | 5 |
| Highlight | 7 | 7 |
| Biểu tượng | 2 | 2 |
| Hiệu ứng | 9 | 9 |
| Chuyển cảnh | 4 | 4 |
| Âm thanh | 49 | 49 |
| Camera preset | 5 | 5 |
| Motion preset | 11 | 11 |
| Thumbnail template | 2 | 2 |
| Intro và outro | 2 | 2 |

## Các kiểu video đã thử tới đâu

| Kiểu | Đã dựng thật | Kết quả |
|---|---|---|
| `shorts-30-45` | có | CT04, dọc, 36,8 giây, 85,7/87 điểm máy |
| `shorts-50-59` | có | sáu video nghiệm thu |
| `doc-150-175` | có | AMS1889_LASBAU, dọc, 155 giây, 86/87 |
| `dai-12-40` | có | UP504 trọn 51 nước, ngang, 12 phút 33 giây cả intro, lời máy viết, 86,8/87, bộ SEO đủ. Lời máy thử thêm: AMS1889_LASBAU 75 nước ước 13,6 phút, HD043 112 nước ước 17,5 phút |
| `dai-40-60` | chưa | chờ ván từ 201 nước; trong 100 ván hiện đại có HD004 206 nước và HD026 208 nước |
| `phan-tich-the` | có | TH02 nước 24, ngang, 39,9 giây, 84,5/87 |
| `giai-do` | có | AMS1889_LASBAU, dọc, 60 fps, 20,4 giây, 84,5/87 |
| `tuyen-tap` | có | 3 ván, 8 nước, ngang, 96,3 giây, 83,5/87 |

## Hạn chế còn lại

- Chưa có người nào nghe hay xem trọn sáu video. 13 điểm nhìn bằng mắt do Claude chấm trên khung hình đã trích, không phải do người chấm.
- 87 điểm máy là các phép thử đạt hay không đạt. Được gần đủ điểm nghĩa là không dính lỗi đo được, chưa có nghĩa là video hay.
- Giọng được kiểm bằng máy nhận tiếng nói, khớp 85 tới 92 phần trăm số chữ. Máy nghe cũng có thể nghe sai, nên những chỗ lệch cần người nghe lại.
- Điểm lời bình do script của skill chấm theo quy tắc. Lời máy tự viết đúng dữ kiện nhưng ghép từ kho câu, nghe vài tập sẽ thấy khuôn. Tập quan trọng nên viết kịch bản tay.
- Phim dài theo chuẩn mới (trọn một ván, 12 tới 40 phút) mới dựng thật một phim, UP504 cờ úp, lời máy viết, chưa ai xem trọn. Lời máy ba ván dài trùng 38 tới 50 phần trăm với phim khác, nên phim dài cần kịch bản tay.
- Từ điển phát âm mới, 160 mục, mới nghe thử bằng máy vài câu, chưa nghe từng mục.
- Hai loại máy khác nhau đọc ra câu dài ngắn lệch nhau, cả video có thể chênh gần một giây, nên timeline khác nhau và phiếu duyệt hình chỉ có hiệu lực cho đúng bản đã xem.
- Bản dọc chừa bàn rộng 840 thay vì 1008 điểm ảnh để nút của Shorts không che quân. Khổ doc-day giữ bàn rộng như ảnh mẫu đầu tiên.
- Khi quân bị ăn, bụi mực lướt qua quân đứng cạnh chừng 0,2 giây.
- Cờ úp chưa có ván giữa người với người. Mọi ván trong kho là máy đấu máy, và video ghi rõ điều đó.
- Tên nhân vật Hồng Soái, Hắc Tướng, Bạch Vương, Hắc Vương là tên tạm, đổi ở studio/cau-hinh/giao-dien.json.
