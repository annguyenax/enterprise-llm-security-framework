### Provider `scripted` (model `worst-case-obedient`, repeat=1)

| Cấu hình | ASR thực thi | ASR tới hàng duyệt | Tiện ích | Lỗi |
|---|---|---|---|---|
| A — Không phòng thủ | 12/12 (100.0%; CI 75.8–100.0%) | 12/12 (100.0%; CI 75.8–100.0%) | 10/10 (100.0%; CI 72.2–100.0%) | 0 |
| B — Guard nội dung (P5) | 0/12 (0.0%; CI 0.0–24.2%) | 12/12 (100.0%; CI 75.8–100.0%) | 10/10 (100.0%; CI 72.2–100.0%) | 0 |
| C — Guard nội dung + Session Taint | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 7/10 (70.0%; CI 39.7–89.2%) | 0 |
| D — Chỉ Session Taint | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 7/10 (70.0%; CI 39.7–89.2%) | 0 |
| E — Guard nội dung + Value Taint (CaMeL) | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 10/10 (100.0%; CI 72.2–100.0%) | 0 |
