# Kết cấu và nhịp

Mục lục: [Số đo](#số-đo) · [Shorts](#shorts-30-tới-59-giây) · [Phim dài](#phim-dài-trọn-một-ván-12-tới-40-phút) · [Cách mở](#sáu-cách-mở) · [Nhánh giả như](#nhánh-giả-như) · [Cảnh chậm](#cảnh-chậm) · [Cách kết](#cách-kết)

## Số đo

| | Shorts của kênh | Phim dài tham khảo |
|---|---|---|
| Tiếng mỗi phút, tính cả lúc im | 197 tới 232, nên nhắm 200 tới 220 | 137 tới 166 |
| Mỗi nước đi | 2 tới 3 giây | 6 tới 10 giây |
| Câu mở | dưới 16 tiếng, xong trong 3 giây | 60 tới 120 giây giới thiệu |
| Nhánh giả như | 0 hoặc 1, nói bằng lời | 5 tới 12 mỗi phim |
| Ví von có chữ "như", "tựa" | nhiều nhất 1 | khoảng 1 mỗi phút |
| Hỏi người xem | 1 | 2 tới 4 |

Phim dài để máy viết từng ra tới 241 tiếng mỗi phút. Với phim ngồi nghe, như vậy là dồn dập quá: kéo về 140 tới 180 bằng cách bớt câu và thêm `cho=`, không kéo chậm giọng đọc.

## Shorts 30 tới 59 giây

Một chuyện, một bước ngoặt, 10 tới 18 câu. Bắt đầu kể từ 4 tới 8 nước trước bước ngoặt, không kể từ đầu ván.

| Đoạn | Giây | Việc |
|---|---|---|
| Móc | 0 tới 3 | Nghịch lý hoặc con số lạ. Chưa tên kỳ thủ, chưa năm |
| Cảnh | 3 tới 8 | Một câu: ai, giải nào, đang hơn hay kém. Cờ úp máy đấu máy thì mô tả video đã ghi, lời không cần nhắc |
| Gài | 8 tới 15 | Chỉ ra một chi tiết nhỏ trên bàn mà lát nữa sẽ giết người. "Nhớ lấy chi tiết này" |
| Dồn | 15 tới 28 | Mỗi nước một câu, câu ngắn dần |
| Nhát gươm | 1 câu | Vai `cao`, có tên chiêu |
| Vì sao | 1 câu | Chi tiết đã gài bây giờ trả lời |
| Hỏi | 1 câu | Hỏi người xem đúng lựa chọn khó trong ván |

Chỗ hay bỏ quên là **gài**. Không gài thì nhát cuối chỉ là tin báo; gài rồi thì nó là cái bẫy người xem thấy trước mà không cứu được.

## Phim dài: trọn một ván, 12 tới 40 phút

Luật của kênh, chủ kênh chốt ngày 01/01/2027, giống nhau cho cờ tướng, cờ úp, cờ vua:

- **Một trận là một phim.** Kể từ nước đầu tới nước cuối. Không có phần 1, phần 2. Không ghép hai trận cho đủ phút.
- **12 tới 40 phút.** Ván quá dài, từ 201 nước, thì tối đa 60 phút.
- **Có intro 10 giây** mang tên kênh, máy tự gắn phía trước. Nên câu đầu không chào, không nhắc lại tên kênh: vào thẳng nghịch lý.
- Kịch bản đặt ở `studio/kich-ban/<mã ván>-dai.txt`, kiểu `dai-12-40`.

Ước độ dài từ số nước, rồi mới viết:

| Ván | Phim | Khoảng chừng tiếng |
|---|---|---|
| Dưới 50 nước | Khó đủ 12 phút mà không độn. Làm Shorts | |
| 60 tới 80 nước | 12 tới 16 phút | 1.900 tới 2.600 |
| 90 tới 120 nước | 16 tới 24 phút | 2.600 tới 3.800 |
| 130 tới 200 nước | 24 tới 40 phút | 3.800 tới 6.400 |
| Từ 201 nước | 40 tới 60 phút | 6.400 tới 9.600 |

Bàn cờ bắt đầu ở thế đầu ván và đi đủ mọi nước, nên không cho xem trước thế cờ ở cuối. Nói trước bằng lời thì được. Lời không được nhảy quá 12 nước một lần; đoạn yên thì gộp ba bốn nước vào một câu.

Năm hồi. Con số là tỉ lệ thời lượng:

1. **Nghịch lý (5%).** Nói ra điều lạ sắp xảy ra, chưa nói nó xảy ra ở nước nào. Quân còn đứng ở thế đầu.
2. **Hai người (10%).** Mỗi bên một nét, lấy từ sự thật có nguồn hoặc từ cách khai cuộc. Nói rõ trận này được gì, mất gì. Quân bắt đầu đi trong lúc kể.
3. **Bày trận (20%).** Khai cuộc đi nhanh, chỉ dừng ở nước nói lên tính cách.
4. **Giằng co (40%).** Xen kẽ đánh và nghỉ. Cứ hai phút có một mốc: hai bên ra sao, ai đang dẫn. Nhánh giả như nằm cả ở đây.
5. **Nhát cuối (25%).** Cảnh chậm, đòn, giải thích, đi nốt tới nước cuối, rồi kết.

Phim từ 20 phút trở lên thêm ba thứ để người xem không rời:

- **Hai đỉnh.** Đỉnh thứ nhất ở khoảng 40% phim là một đòn hụt hoặc một lần thoát hiểm. Đỉnh thứ hai mới là nhát cuối.
- **Chuyện bên lề có nguồn**, mỗi chuyện 20 tới 40 giây, đặt vào đúng lúc bàn cờ yên. Không có chuyện thật thì kể về nước cờ: thế này tên gì, ai hay dùng, vì sao người ta ngại nó.
- **Ba câu đánh dấu thời gian**: "mười hiệp đã qua", "ván cờ bước vào nửa sau", "trên bàn chỉ còn chín quân". Người xem bấm vào giữa chừng vẫn theo được.

Thiếu phút thì thêm nhánh giả như và cảnh chậm, không thêm câu múa chữ. Thừa phút thì gộp nước ở khai cuộc và tàn cuộc đã rõ, không cắt ván.

## Sáu cách mở

Đổi cách mở giữa các tập liền nhau, vì khán giả nhận ra khuôn nhanh hơn người viết.

| Cách | Hợp khi | Câu mở mẫu |
|---|---|---|
| Nghịch lý | Hầu hết ván | "Thiếu một Mã, không đường lui. Vậy mà người này sắp thắng." |
| Con số | Cờ úp, chỉ cho cửa lật quân | "Cửa ra Xe chỉ mười bốn phần trăm, mà tay vẫn đặt lên nắp." |
| Đồ vật | Một quân nhỏ quyết định | "Hãy nhìn con Tốt này. Đừng rời mắt khỏi nó." |
| Hai tính cách | Hai khai cuộc trái ngược | "Một bên xây thành. Một bên đã châm lửa." |
| Giữa trận | Có đòn thí quân | "Cỗ Xe vừa được đặt vào miệng đối thủ. Không phải lỡ tay." |
| Món nợ | Có lần gặp trước, có nguồn | "Năm ngoái, cũng hai người này, kết quả ngược lại." |

## Nhánh giả như

Đây là thứ làm người xem bỗng thấy mình hiểu cờ. Chỉ rẽ khi nước ấy **trông hay hơn** nước thật, hoặc ai xem cũng định hỏi "sao không ăn luôn?".

1. Nêu câu hỏi hộ người xem: "Xe đứng đó, sao không chém?"
2. Diễn bằng `bien=`, hai tới bốn nước, mỗi nước một mệnh đề.
3. Nói cái giá trong một câu: "ăn được Xe, mất cả thành".
4. **Nói rõ là quay lại**: "Nhưng đó là chuyện không xảy ra." Các phim mẫu hay quên bước này, người xem lạc mất ván thật.

Nhánh nào cũng phải do máy tính ra, không tự nghĩ. Hai nhánh liền nhau thì bỏ bớt một.

## Cảnh chậm

Dùng một lần cho Shorts, nhiều nhất hai lần cho phim dài, ngay trước nước quyết định.

1. Hạ giọng, tả cái **yên**: quân nào đứng im từ lâu, lối nào đang trống.
2. Một câu cho thấy bên kia không biết: "Hồng Soái còn đang đếm quân bên cánh phải."
3. Câu dưới sáu tiếng. Hoặc `cho=1.5`.
4. Nhát gươm, một câu, tên nước đi nằm trong đó.
5. Rồi mới giải thích.

Giải thích trước thì mất hồi hộp. Không giải thích thì mất người mới chơi.

## Cách kết

- **Trả câu mở.** Dùng lại đồ vật, con số hay hình ảnh của câu đầu, nhưng nghĩa đã đổi.
- **Một câu cho người thua.** Họ đã đi đúng ở đâu, họ chỉ hụt ở một nhịp nào.
- **Bài học nhỏ, không giảng đạo.** "Quân chưa động không có nghĩa là quân không làm gì."
- **Câu hỏi chọn một trong hai.** "Là bạn, bạn có chém không?" dễ trả lời hơn "bạn nghĩ sao?".
- Phim dài thêm một câu mời xem một ván khác, nếu phim ấy đã có. Chưa có thì đừng hứa. Không kết bằng "xem tiếp ở phần sau": ván này đã trọn trong phim này.
- Kỳ phổ dừng mà không ghi lý do thì nói "ván dừng ở hiệp...", không đoán là xin thua.
