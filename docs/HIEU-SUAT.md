# Hiệu suất

File này do `python3 -m studio bao-cao` ghi ra. Đo lại bằng `python3 -m studio do`.

## Máy của GitHub Actions

4 nhân x86_64, không GPU. studio do: chỉ tính khâu dựng hình và nén H.264, 1080p 30 fps, mức 'chuan'.

| Khổ | Hình | Dựng mất | Khung mỗi giây | So với thời gian thực | RAM mỗi tiến trình | Tiến trình | CPU | Dung lượng |
|---|---|---|---|---|---|---|---|---|
| ngang | 10 giây | 18.2 giây | 16.4 | 0.55 lần | 531 MB | 1 | 176% | 2.2 MB |
| ngang | 60 giây | 64.6 giây | 27.9 | 0.93 lần | 753 MB | 4 | 370% | 9.5 MB |
| doc | 10 giây | 13.6 giây | 22.0 | 0.73 lần | 510 MB | 1 | 217% | 2.3 MB |
| doc | 60 giây | 51.1 giây | 35.2 | 1.17 lần | 652 MB | 4 | 384% | 9.6 MB |

Đây là số dùng để tính kế hoạch. x264 chạy đúng thiết lập 'fast, crf 18'.

## Máy phát triển

2 nhân x86_64, không GPU. studio do: chỉ tính khâu dựng hình và nén H.264, 1080p 30 fps, mức 'chuan'.

| Khổ | Hình | Dựng mất | Khung mỗi giây | So với thời gian thực | RAM mỗi tiến trình | Tiến trình | CPU | Dung lượng |
|---|---|---|---|---|---|---|---|---|
| ngang | 10 giây | 12.0 giây | 24.9 | 0.83 lần | 494 MB | 1 | 133% | 2.7 MB |
| ngang | 60 giây | 55.4 giây | 32.5 | 1.08 lần | 769 MB | 2 | 196% | 10.9 MB |
| doc | 10 giây | 10.1 giây | 29.8 | 0.99 lần | 490 MB | 1 | 142% | 2.8 MB |
| doc | 60 giây | 40.6 giây | 44.3 | 1.48 lần | 643 MB | 2 | 197% | 11.5 MB |

Máy này tự ép x264 sang 'veryfast, crf 15', nên dung lượng và tốc độ nén không so được với bảng trên.

## Cả dây chuyền, sáu video mẫu

| Video | Dựng hình | Cả dây chuyền |
|---|---|---|
| Cờ vua dọc | 0.2 giây | 42 giây |
| Cờ vua ngang | 0.2 giây | 51 giây |
| Cờ tướng dọc | 0.1 giây | 19 giây |
| Cờ tướng dọc | 0.2 giây | 20 giây |
| Cờ tướng ngang | 0.2 giây | 23 giây |
| Cờ úp dọc | 0.2 giây | 27 giây |
| Cờ úp dọc | 0.1 giây | 22 giây |
| Cờ úp ngang | 0.2 giây | 26 giây |
| Cờ vua dọc | 0.1 giây | 24 giây |
| Cờ vua dọc | 0.1 giây | 24 giây |
| Cờ vua ngang | 0.1 giây | 26 giây |
| Cờ tướng dọc | 0.2 giây | 35 giây |
| Cờ tướng ngang | 0.3 giây | 40 giây |
| Cờ úp dọc | 0.2 giây | 42 giây |
| Cờ úp ngang | 0.3 giây | 51 giây |

Số này là khi phân tích engine và giọng đọc đã có trong cache. Làm lần đầu trên GitHub, một video cờ tướng một phút mất 234 giây, trong đó phân tích mức `deep` 120 giây và đọc giọng 22 giây.
