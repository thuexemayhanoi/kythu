# kythu
Kênh 3 loại cờ: cờ tướng, cờ úp, cờ vua. Bình luận theo phong cách kiếm hiệp.

## Chuẩn của kênh

**Hình**
- Cờ tướng: bàn xanh ngọc viền vàng, quân gỗ kem dày.
- Cờ úp: cùng bàn, cùng quân. Quân úp để trơn, không chữ, không hình, chỉ có viền đỏ hoặc viền đen. Hai Tướng để ngửa.
- Cờ vua: ô xanh lá và kem, tọa độ nằm trong ô, bộ quân tự vẽ.
- Video ngang 1920x1080: bàn cờ ở giữa, thông tin hai kỳ thủ hai bên.
- Video dọc 1080x1920: bàn cờ ở giữa, phía trên để tên trận.
- Không in phụ đề lên hình. Phụ đề nộp riêng bằng file SRT để người xem tự bật.

**Lời bình**
- Chất kiếm hiệp tối thiểu 70%.
- Chốt nước đi trước, viết lời sau. Lời tới đâu, quân chạy tới đó.
- Nước đi phải được máy kiểm tra đúng luật.
- Nhân vật và tên chiêu tự đặt, không mượn của tác giả nào.

## Thư mục `ban-co`

| Tệp | Việc |
|---|---|
| `anh/` | 6 ảnh mẫu: 3 loại cờ, mỗi loại một khổ dọc và một khổ ngang |
| `ban.py` | Vẽ bàn cờ: `xq()` cho cờ tướng và cờ úp, `cv()` cho cờ vua |
| `quan.py` | Bộ quân cờ vua tự vẽ |
| `khung.py` | Bố cục ngang, đi quân và kiểm tra luật cờ tướng |
| `nen.py` | Vẽ phông nền trăng núi |
| `anh_mau.py` | Xuất lại 6 ảnh mẫu |

Chạy lại:

```sh
sudo apt install fonts-noto-cjk fonts-dejavu
cd ban-co
pip install -r requirements.txt
python3 anh_mau.py
```

Phông chữ Charm và Be Vietnam Pro dùng giấy phép OFL, kèm trong `ban-co/font`.
