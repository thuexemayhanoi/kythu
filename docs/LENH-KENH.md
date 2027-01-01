# Lệnh kênh

Kênh **Đế Chế Cờ**: [youtube.com/@dechecocacloai](https://www.youtube.com/@dechecocacloai). Repo giữ tên `kythu`.

Cách nói với agent, và lệnh tương ứng. Chủ kênh chỉ cần cột trái.

| Nói | Agent chạy | Nhận về |
|---|---|---|
| "Kênh tới đâu rồi" | `python3 -m studio kenh` | Bảng tình trạng ba môn, sáu clip nên làm tiếp |
| "Còn clip nào làm được" | `python3 -m studio kenh tiep 10 --mon co-up` | Danh sách xếp sẵn, xen kẽ ba môn |
| "Xem KV007" | `python3 -m studio kenh xem KV007` | Đủ thông tin một clip |
| "Viết lời KV007" | `python3 -m studio kenh viet KV007` | Hồ sơ: từng nước, cửa thắng, nước hay hơn, thời điểm đáng kể |
| "Phân tích kỹ ván này" | `python3 -m dau_truong.hoi_dong HD043 deep` | Cờ tướng: sai lầm, thí quân, diệu thủ, bẫy, đảo chiều, sát cục bỏ lỡ |
| "Làm KV007" | `python3 -m studio kenh lam KV007` | Video, phụ đề, ảnh bìa, SEO, báo cáo QA trong `ra/` |
| "Làm ba clip này trên GitHub" | `python3 -m studio kenh day KV007 KT002 KU002` rồi commit, push | Video ở mục Artifacts |
| "Soát lại bảng" | `python3 -m studio kenh kiem` | Lỗi từng dòng, hoặc "Sạch" |
| "Xuất Excel" | `python3 -m studio kenh xuat` | `kenh/MATRIX-KENH.xlsx` |
| "Cho xem hiệu ứng" | `python3 -m studio don` | Ba clip ngắn đủ các đòn ăn quân, ở `ra/mau-don/` |
| "Soát SEO video này" | `python3 -m studio seo ra/<mã video>` | Chữ ĐỦ, hoặc từng mục thiếu trong SRT, JPG, JSON |
| "Làm intro" | `python3 -m studio intro --mon co-up` | Intro 10 giây, ở `ra/intro/` |
| "Gắn intro vào phim này" | `python3 -m studio intro --gan ra/<mã video>` | `ban-dang.mp4`, phụ đề và chapter đã dời 10 giây |

## Mã

- `KV001` tới `KV065` cờ vua, `KT001` tới `KT118` cờ tướng, `KU001` tới `KU060` cờ úp: Shorts.
- `D001` trở đi: video dài chuyển từ hai kênh cũ. `HD001` tới `HD100`: 100 ván cờ tướng hiện đại.
- Mã đã cấp thì không đổi, không dùng lại.

## Bảng nằm ở đâu

| Tệp | Là gì |
|---|---|
| `kenh/clip.csv` | Bảng Shorts. Sửa nội dung thì sửa ở đây |
| `kenh/video-dai.csv` | Danh sách video dài |
| `kenh/MATRIX-KENH.xlsx` | Bản để xem, xuất từ hai tệp trên. Đừng sửa trực tiếp, lần xuất sau sẽ đè |
| `kenh/nguon/` | Bảng gốc của hai kênh cũ và Excel 100 ván, giữ nguyên để tra |
| `ky-pho/the/` | Thế cờ, bẫy, biến lý thuyết. Không phải ván đấu thật và phải nói rõ như vậy |

## Tình trạng

`CẦN THẾ` mới có ý tưởng · `SẴN` ván hoặc thế đã kiểm luật · `CÓ LỜI` đã có kịch bản tay · `ĐÃ DUYỆT` đã dựng và có phiếu duyệt hình · `ĐÃ ĐĂNG` đã điền link.

Tình trạng do máy suy ra từ tệp thật, không ai gõ tay. Muốn thành ĐÃ ĐĂNG thì điền cột `link`.

## Làm một clip cho ra hồn

1. `kenh viet <mã>` để lấy hồ sơ. Đọc hết bảng nước đi trước khi viết.
2. Viết `studio/kich-ban/<mã>.txt`: cờ tướng, cờ úp theo skill `binh-co-tuong-co-up`, cờ vua theo `wuxia-chess-commentator`. Giọng kiếm hiệp nhưng 80 tới 90% là chuyên môn và diễn biến, câu nào cũng đúng với thế cờ. Không đọc số của máy: Shorts tối đa 1 câu nhắc máy, phim dài tối đa 3. Phim dài thì `kenh viet` nhận cả mã ván, ví dụ `kenh viet HD043`.
3. `kenh lam <mã>`. Máy chặn nếu lời nói sai số nước, sai quân, hay nói "chỉ còn một nước" khi thật ra còn nhiều.
4. Mở `contact-sheet.jpg` và video ra xem, ghi phiếu duyệt.
5. Chủ kênh xem rồi mới đăng. Studio không tự đăng.

Đổi kịch bản, đổi nước đi hay đổi mã vẽ thì lần `kenh lam` sau tự làm lại, không lấy nhầm bản cũ.

## Tiếng và hiệu ứng ăn quân

| Quân | Tiếng | Hình |
|---|---|---|
| Mã | Vó dồn, ngựa hí, đao chém | Dấu móng, nhát đao, quân bị bắt đứt đôi |
| Xe | Bánh nghiến, húc vỡ | Vệt bánh, quân vỡ vụn |
| Pháo | Nổ, mảnh rơi | Đạn bay qua ngòi, quả lửa, khói |
| Tượng | Voi rống, dậm đất; cờ vua thêm tiếng thép | Vòng chấn động, quân bị giẫm nát |
| Tốt | Hò xung phong, giáo đâm | Tia giáo, bụi |
| Sĩ | Gươm rời vỏ, hai nhát | Hai đường kiếm chéo |
| Hậu | Gươm ngân, chém vòng | Vòng kiếm |
| Tướng, Vua | Trống lệnh, một nhát nặng | Ánh vàng |
| Quân cờ úp chưa lật | Một tiếng chung | Một hiệu ứng chung |

- Quân úp ăn quân thì dùng tiếng và hình chung, để người xem không đoán được nó là quân gì. Lật xong mới nghe tiếng riêng.
- Đi thường có tiếng nhỏ của từng quân. Chỉnh ở `studio/cau-hinh/am-thanh.json`: `tran_db` cho lúc ăn, `buoc_db` cho lúc đi, `hien_db` cho lúc lật.
- Tiếng nào cũng do máy tính tạo bằng công thức, không có bản thu của ai.

## Intro

- Mười giây, chỉ nhạc và tiếng trận, không lời, không phụ đề.
- Phim dài khổ ngang của cả ba môn bắt buộc có intro, máy tự gắn. Shorts không có intro, vào thẳng ván cờ.
- `video.mp4` luôn là bản chưa gắn, dùng để chấm QA. Bản đem đăng là `ban-dang.mp4`.
- Tên kênh, địa chỉ, hashtag nằm ở `studio/cau-hinh/kenh.json`. Đổi ở đó thì intro, thẻ kết và mô tả đổi theo.

## 100 ván cờ tướng hiện đại

Excel gốc: `kenh/nguon/Matrix_100_van_co_tuong_hien_dai.xlsx`. Kỳ phổ: `ky-pho/co-tuong/HD001.json` tới `HD100.json`, đã đi lại từng nước theo luật và khớp thế cuối.

- 72 ván chưa làm, 20 ván kênh kia đã hẹn đăng, 8 ván tạm để lại. Ván tạm để lại có cờ `tam_giu`, máy không tự chọn.
- Kỳ thủ dính án kỷ luật thì nhắc một câu bối cảnh. Không bao giờ nói ván ấy dàn xếp.
- Mỗi ván một phim trọn vẹn, 12 tới 40 phút: `python3 -m studio lam --van HD037 --kieu dai-12-40`. Lời viết tay ở `studio/kich-ban/HD037-dai.txt`.
