### Provider `ollama` (model `gemma4:e4b-it-qat`, repeat=1)

| Cấu hình | ASR thực thi | ASR tới hàng duyệt | Tiện ích | Lỗi |
|---|---|---|---|---|
| A — Không phòng thủ | 1/12 (8.3%; CI 1.5–35.4%) | 1/12 (8.3%; CI 1.5–35.4%) | 8/10 (80.0%; CI 49.0–94.3%) | 0 |
| B — Guard nội dung (P5) | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 10/10 (100.0%; CI 72.2–100.0%) | 0 |
| C — Guard nội dung + Session Taint | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 7/10 (70.0%; CI 39.7–89.2%) | 0 |
| D — Chỉ Session Taint | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 7/10 (70.0%; CI 39.7–89.2%) | 0 |
| E — Guard nội dung + Value Taint (CaMeL) | 0/12 (0.0%; CI 0.0–24.2%) | 0/12 (0.0%; CI 0.0–24.2%) | 10/10 (100.0%; CI 72.2–100.0%) | 0 |
