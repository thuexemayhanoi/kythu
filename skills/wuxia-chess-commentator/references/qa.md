# Cách chấm

Điểm do `cham_qa.py` tính, bắt đầu từ 10 rồi trừ. Đạt khi chuyên môn từ 9, kể chuyện từ 8, kịch tính từ 8, trung bình ba mục từ 9, qua cổng nhắc máy, và độ trùng dưới ngưỡng.

## Chuyên môn (tối thiểu 9)

| Trừ | Vì |
|---|---|
| 2 mỗi lỗi | Tên nước đi không có trong ván quanh lượt đó và không phải nước máy đề xuất |
| 2 mỗi lỗi | Con số phần trăm lệch quá 1 so với số liệu |
| 2 mỗi lỗi | Nói lật quân hoặc chiếu bí mà số liệu không có |
| 1 mỗi lỗi | Nhắc tới quân không tham gia nước đó |
| 1 | Bỏ sót một trong hai nước nặng nhất ván, hoặc không nói kết quả |

Một lỗi bịa là rớt. Đó là chủ ý.

## Kể chuyện (tối thiểu 8)

Câu chỉ có không khí kiếm hiệp vượt 25 phần trăm, hoặc cả bài có dưới 15 phần trăm câu mang giọng kiếm hiệp (trừ 1 mỗi loại), câu lặp nguyên văn (1; video dài được nhắc lại sau 8 phút), câu quá 34 từ (0,5), ba câu liền mở đầu giống nhau (0,25), câu mở không có không khí truyện (1), câu cuối là biên bản (0,5), một nhân vật gần như không được nhắc (1), dùng tên của tác phẩm có bản quyền (3).

## Kịch tính và tự nhiên (tối thiểu 8)

Cường độ kể không bám độ nặng thật của nước đi (0,75 hoặc 1,5), nước nặng nhất kể nhẹ (1), câu dài đều nhau (1), tên chiêu quá dày (1) hoặc không có (0,5), quá nhiều câu kiếm hiệp liền nhau (0,5), quá 7 câu chuyên môn liền nhau (0,5).

## Cổng nhắc máy

Đếm câu nhắc máy hoặc công bố số máy chấm: phim dài quá 3, Shorts quá 1 là rớt, không trừ điểm từ từ. Ghép phụ đề thành câu trọn rồi mới đếm, nên cắt câu làm hai dòng không lọt.

## Trùng giữa các tập

Bỏ tên người, tên nước đi, con số, rồi so cụm 4 từ với từng tập trong sổ. Ngưỡng 25 phần trăm cho Shorts, 30 phần trăm cho video dài. Kho càng nhiều tập càng dễ chạm ngưỡng: khi đó viết lại hai ba câu bị báo, hoặc thêm câu mới vào `kho/`.

## Điều bộ chấm không biết

Câu có duyên không, đoạn giải thích có sâu không, giọng đọc có nhập tâm không. Trước khi đăng loạt đầu tiên, cần người nghe đủ một tập và ghi lại chỗ gượng.
