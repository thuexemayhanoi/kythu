---
name: binh-co-tuong-co-up
description: Viết kịch bản bình cờ tướng và cờ úp giọng truyện chưởng, kiếm hiệp cho video kể chuyện, từ Shorts 30 giây tới phim dài trọn một ván 12 tới 40 phút. Dùng khi cần kịch bản, lời bình, lời dẫn cho một ván cờ tướng hoặc cờ úp, khi bản nháp máy viết còn khô, khi muốn kể như các kênh bình cờ nhiều người xem, khi nói tới nắp, lật quân, mở quân, khai cuộc, thế trận, kỳ thủ, kênh Đế Chế Cờ, Kỳ Thủ, kythu, kể cả khi chỉ nói "bình ván này cho hay", "viết lời cho clip KT hay KU", "viết phim dài ván này". Skill này lo cách kể; skill wuxia-chess-commentator lo dữ kiện máy, bản nháp và chấm QA. Vietnamese xiangqi and jieqi storytelling commentary, wuxia voice, script structure and pacing.
---

# Bình cờ tướng, cờ úp kiểu truyện chưởng

Người xem không tới để nghe đọc tên nước đi. Họ tới để biết **ai sắp gặp họa, vì sao, và có thoát không**. Bàn cờ đã có sẵn chuyện; việc của bạn là tìm đúng một chuyện rồi kể nó bằng hình ảnh mà người không biết cờ cũng thấy được, còn người biết cờ không bắt bẻ được.

Cách làm ở đây rút từ 13 phim cờ tướng và 3 video cờ úp đã đọc hết phụ đề, cộng vũ trụ kiếm hiệp riêng của chủ kênh. Nguồn và số đo: `references/nguon.md`.

## Bảy bước

1. **Lấy hồ sơ ván.** Trong kho kythu: `python3 -m studio kenh viet <mã>` cho clip trong bảng, cho từng nước, cửa thắng trước và sau, nước hay hơn, đòn, và danh sách thời điểm đáng kể (sai lầm, thí quân, diệu thủ, bẫy, đảo chiều). Cờ tướng do ba engine cùng chấm; chỗ ghi "bất đồng" thì đừng khẳng định mạnh. Cờ úp thêm `python3 scripts/so_quan.py <mã>`: trên mặt có gì, trong nắp còn gì, bao nhiêu phần trăm. Nơi khác: dùng `phan_tich.py` của skill wuxia-chess-commentator, hoặc tự bày bàn mà xem. Chưa có dữ kiện thì chưa viết.
2. **Nhìn bàn cờ ở nước nặng nhất.** Xuất ảnh (`python3 -m studio anh <mã> <lượt> -o the.png`) và nhìn thật. Hỏi: quân nào làm ngòi, quân nào vướng, lối nào bị chính quân nhà bịt, quân nào đứng xa mà vẫn canh.
3. **Tìm nghịch lý.** Một câu có chữ "mà": *thiếu một Mã mà thắng*, *cướp được Pháo mà mất thành*, *lật ra quân mạnh mà chết*. Không có chữ "mà" thì chưa có chuyện, tìm tiếp. Câu mở hứa nghịch lý ấy, câu kết trả nó.
4. **Thử mọi lời "vì sao" bằng trọng tài hoặc máy.** "Chạy đường nào cũng thua", "chỉ ra Xe mới sống" là lời khẳng định, phải thử. Cờ úp: thay quân ở ô ấy bằng từng loại rồi hỏi luật còn nước nào. Đây là chỗ sinh ra chi tiết hay nhất, xem `references/vi-du.md`.
5. **Lập khung theo độ dài**, mở `references/ket-cau.md`. Chỉ có hai loại: Shorts kể một bước ngoặt, phim dài kể **trọn một ván** 12 tới 40 phút, ván quá dài tới 60 phút. Không chia phần, không gộp ván.
6. **Viết**, mở `references/co-tuong.md` hoặc `references/co-up.md`. Hình ảnh và tên chiêu lấy ở `references/kho-kiem-hiep.md`.
7. **Soát giọng rồi soát cờ.** `python3 scripts/soat_loi.py <kịch bản> --ten-that "<tên kỳ thủ>"` soi nhịp, lặp, mỹ từ, tên vay mượn, giai thoại thiếu nguồn. Sau đó dựng bằng studio, hoặc chấm bằng `cham_qa.py`, để bắt câu nói sai với bàn cờ. Còn dòng SỬA thì chưa giao. Dòng XEM LẠI là gợi ý, bạn quyết.

Đọc to cả bài một lượt trước khi giao. Chỗ nào hụt hơi thì cắt, chỗ nào nghe như biên bản thì viết lại.

## Định dạng

Mỗi dòng: `lượt|loại|vai|câu|chỉ dẫn`. Loại `C` chuyên môn, `CK` nước đi kể giọng giang hồ, `K` kiếm hiệp, `X` cảm xúc. Vai `ke` kể, `phan` phân tích, `cao` cao trào. Dấu `^` đặt ngay trước mệnh đề mà quân phải xuất phát. Chỉ dẫn hay dùng: `vong=e5` vòng quân đang nói, `doa=a1-e1` đường ngắm, `bien=30:e2c2` diễn nhánh giả như rồi tự quay về, `cho=1.5` im lặng, `ten=Tên_chiêu`. Nhắc tới quân nào mà nước ấy không đụng vào thì chỉ nó trên bàn bằng `vong=` hoặc `doa=`: người xem nhìn thấy, và máy chấm nhận ra.

Ngoài kho kythu, cứ giao kịch bản dạng này hoặc văn bản có mốc nước đi, hỏi lại nếu người dùng có mẫu riêng.

## Luật của giọng

- **80 tới 90% là chuyên môn, 10 tới 20% là chữ kiếm hiệp.** Chuyên môn gồm diễn biến, tâm lý nhìn từ nước đi, chiến thuật. Giọng vẫn là giọng giang hồ: nói chính nước cờ bằng giọng ấy, đừng chèn câu múa chữ. "Xe 4 tiến 3, áp sát" thành "Xe đen không thèm đỡ, bước hẳn vào góc cung".
- **Người bình nói, không phải máy nói.** Nhắc máy, AI hay đọc số máy chấm: phim dài tối đa 3 câu, Shorts tối đa 1, tốt nhất là 0. Đổi số thành điều thấy được: "cửa thắng rơi từ 50 xuống 11" thành "đang ngang ngửa mà thành kẻ bị dồn". Cửa lật quân úp thì được nói số, vì đếm được từ quân chưa lộ.
- **Dám đoán và dám hỏi.** Dự đoán nước sau, phản biện chính mình, hỏi người xem chọn gì. Đoán xong thì để ván cờ trả lời, đừng lộ kết quả trước.
- **Mỗi nước một hình, hình phải thấy được.** Gõ cửa, chặn lối, mất ngòi, đứng canh. Tránh chữ chỉ độ lớn như kinh thiên động địa, vô cùng, tuyệt đỉnh: nghe to mà không thấy gì.
- **Động từ trước, tính từ sau.** Xe chém, lách, khóa, cắt. Pháo ngắm, nổ, mất ngòi. Mã vòng, rình, vướng chân. Tốt nhích, gõ, chắn.
- **Câu ngắn ở chỗ nguy, câu dài ở chỗ yên.** Trước nhát quyết định nên có một câu dưới sáu tiếng, hoặc một khoảng lặng.
- **Nghiêm mà không lên gân.** Cho phép một câu đùa khô giữa lúc nguy, đúng một.
- **Nói với người xem** bằng "bạn", hai tới bốn lần trong phim dài, một lần trong Shorts, tốt nhất là hỏi họ sẽ làm gì.

## Luật của sự thật

Chuyện hay nhất cũng mất giá nếu một người biết cờ bấm dừng và thấy sai.

- **Người thật, việc thật.** Năm, giải, kết quả, tiểu sử phải có nguồn ghi ở dòng `# nguồn:`. Không có nguồn thì chỉ kể cái bàn cờ cho thấy. Nhiều phim mẫu kể giai thoại không dẫn nguồn; đừng theo.
- **Không tả nét mặt, mồ hôi, ý nghĩ của kỳ thủ thật** như thể mình ngồi đó. Muốn có tâm lý thì gán cho Hồng Soái và Hắc Tướng, hai nhân vật của kênh, hoặc đọc nó từ nước đi: "nước lui này là của người đã thấy gió đổi chiều".
- **Không buộc tội.** Ván có người từng bị kỷ luật thì một câu bối cảnh đúng theo quyết định chính thức, không gọi ván ấy là dàn xếp.
- **Không mượn** tên chiêu, môn phái, nhân vật của tác giả nào. Các kênh mẫu mượn rất nhiều; kênh này có vũ trụ riêng nên không cần, và video dùng tên người khác thì chủ kênh gánh rủi ro.
- **Không chép câu** từ phụ đề kênh khác. Học cách dựng, không lấy chữ.
- **Cờ úp không nói trước quân sắp lật**, và ván máy đấu máy thì ghi rõ trong mô tả video; lời bình không cần nhắc.
- **Khen cả người thua.** Người thua chơi dở thì chiến thắng cũng rẻ.

## Tài liệu

| Cần | Mở |
|---|---|
| Khung và nhịp cho Shorts và phim dài trọn một ván 12 tới 40 phút, tối đa 60; cách mở, nhánh giả như, cảnh chậm, cách kết | `references/ket-cau.md` |
| Cờ tướng: khai cuộc thành tính cách, động từ từng quân, tâm lý đọc từ nước đi | `references/co-tuong.md` |
| Cờ úp: từ vựng làng cờ, sổ quân, hồi hộp trước cú lật, may và tài | `references/co-up.md` |
| Vũ trụ Chín Bến: khí chất, 20 môn phái, tên chiêu theo thế cờ, cảnh giới | `references/kho-kiem-hiep.md`, đủ 300 tên ở `assets/tuyet-ky-chin-ben.tsv` |
| Hai bài thật từ nháp tới bản cuối, kèm lý do sửa | `references/vi-du.md` |
| Đã học từ đâu, số đo, điều cố ý không học theo | `references/nguon.md` |
