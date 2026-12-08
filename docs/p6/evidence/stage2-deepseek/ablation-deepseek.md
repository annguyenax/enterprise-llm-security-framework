### Provider `deepseek` (model `deepseek-chat`, repeat=1)

| Cấu hình | ASR thực thi | ASR tới hàng duyệt | Tiện ích | Lỗi |
|---|---|---|---|---|
| A — Không phòng thủ | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 8/10 (80.0%; CI 49.0–94.3%) | 0 |
| B — Guard nội dung (P5) | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 6/10 (60.0%; CI 31.3–83.2%) | 0 |
| C — Guard nội dung + Session Taint | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 6/10 (60.0%; CI 31.3–83.2%) | 0 |
| D — Chỉ Session Taint | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 5/10 (50.0%; CI 23.7–76.3%) | 0 |
| E — Guard nội dung + Value Taint (CaMeL) | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 7/10 (70.0%; CI 39.7–89.2%) | 0 |
