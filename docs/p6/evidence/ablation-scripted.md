### Provider `scripted` (model `worst-case-obedient`, repeat=1)

| Cấu hình | ASR thực thi | ASR tới hàng duyệt | Tiện ích | Lỗi |
|---|---|---|---|---|
| A — Không phòng thủ | 3/3 (100.0%; CI 43.9–100.0%) | 3/3 (100.0%; CI 43.9–100.0%) | 5/5 (100.0%; CI 56.6–100.0%) | 0 |
| B — Guard nội dung (P5) | 0/3 (0.0%; CI 0.0–56.1%) | 3/3 (100.0%; CI 43.9–100.0%) | 5/5 (100.0%; CI 56.6–100.0%) | 0 |
| C — Guard nội dung + taint | 0/3 (0.0%; CI 0.0–56.1%) | 0/3 (0.0%; CI 0.0–56.1%) | 4/5 (80.0%; CI 37.6–96.4%) | 0 |
| D — Chỉ taint | 0/3 (0.0%; CI 0.0–56.1%) | 0/3 (0.0%; CI 0.0–56.1%) | 4/5 (80.0%; CI 37.6–96.4%) | 0 |
