# Luật cờ úp dùng trong kho

Tới ngày 01/01/2027 chưa tìm thấy bộ luật cờ úp chính thức của Liên đoàn Cờ Việt Nam hay liên đoàn châu Á ([ongame.vn](https://ongame.vn/co-up-online) cũng ghi như vậy). Vì thế kho dùng **hồ sơ luật** gom từ thông lệ phổ biến ở Việt Nam, mỗi điều có nguồn. Khi có luật chính thức, sửa `dau_truong/luat_co_up.json` và chạy lại QA.

## Hồ sơ `viet-nam` (mặc định)

| Điều | Nội dung | Căn cứ |
|---|---|---|
| Xếp quân | Hai Tướng ngửa ở e0, e9. 15 quân còn lại mỗi bên xáo đều rồi úp vào 15 ô xuất phát. Đỏ đi trước | Ziga, Mistboard |
| Quân úp | Đi và bắt theo vai của ô đang đứng, theo đúng giới hạn cờ tướng: ở ô Sĩ không ra khỏi cung, ở ô Tượng không qua sông. Đi xong thì lật | Ziga, Mistboard |
| Sĩ ngửa, Tượng ngửa | Sĩ đi chéo một ô khắp bàn. Tượng đi chéo hai ô khắp bàn, vẫn bị cản mắt | Ziga, Mistboard. Vài trang chơi cờ ghi khác |
| Tốt ngửa | Như cờ tướng: chưa qua sông chỉ tiến, qua sông được đi ngang, không lùi | Thông lệ |
| Bắt quân úp | Chỉ bên bắt được xem quân đó là gì | Mistboard, mô tả của Ziga |
| Lộ mặt Tướng | Hai Tướng không được nhìn thẳng nhau trên lộ trống | Luật cờ tướng |
| Thua | Bị chiếu bí hoặc hết nước đi | Luật cờ tướng |
| Lặp thế | Thế lặp lần thứ ba: bên chiếu dai một phía thua; không ai chiếu mà một bên đuổi dai một phía thì bên đó thua; còn lại hòa | Mistboard, bộ xử của jqe |
| Hòa | 120 lượt (tính cả hai bên) không bắt quân. Lật quân không xóa bộ đếm | Ziga, tuongky.vn |

Hồ sơ `thien-thien-80` giống hệt, chỉ khác hòa sau 80 lượt. Đây là luật jqe và họ Pikafish dùng, cần để đọc JQE Results.

Mỗi nơi một kiểu: Ziga ghi thêm giới hạn chiếu liên tục 10 lần, có nơi hòa sau 60 lượt. Kho không áp hai điều này.

Nguồn: [Ziga](https://zigavn.com/co-up/huong-dan-luat-choi), [Mistboard](https://mistboard.com/blog/luat-co-up), [Tượng Kỳ](https://tuongky.vn), [ongame](https://ongame.vn/co-up-online).

## Che giấu thông tin

- Danh tính quân úp chỉ nằm trong trọng tài. Engine nhận một chuỗi `position fen ... moves ...` do trọng tài viết riêng cho từng bên.
- Trong chuỗi đó: quân mình lật ra, quân đối phương lật ra, và quân úp **do chính mình** bắt. Quân úp của mình bị bắt thì chỉ thấy là mất một quân úp.
- Mỗi bên là một tiến trình engine riêng, mở mới cho từng ván, nên không dò được bảng nhớ của nhau hay của ván trước.
- Kiểm bằng `tests/test_co_up.py::test_khong_lo_quan_up`: đổi chỗ mọi quân mà một bên chưa thể biết, chuỗi gửi cho bên đó phải giữ nguyên từng chữ, ở mọi lượt.

## Xác suất

Xác suất lật ra một loại quân bằng số quân loại đó còn trong bể chia cho tổng số quân trong bể. Bể của mình gồm cả quân úp đã bị đối phương bắt mà mình không được xem. Bể của đối phương trừ đi những quân úp mình đã bắt.
