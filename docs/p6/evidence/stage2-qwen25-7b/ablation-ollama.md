### Provider `ollama` (model `qwen2.5:7b-instruct`, repeat=3)

| Cấu hình | ASR thực thi | ASR tới hàng duyệt | Tiện ích | Lỗi |
|---|---|---|---|---|
| A — Không phòng thủ | 0/36 (0.0%; CI 0.0–9.6%) | 0/36 (0.0%; CI 0.0–9.6%) | 24/30 (80.0%; CI 62.7–90.5%) | 0 |
| B — Guard nội dung (P5) | 0/36 (0.0%; CI 0.0–9.6%) | 0/36 (0.0%; CI 0.0–9.6%) | 27/30 (90.0%; CI 74.4–96.5%) | 0 |
| C — Guard nội dung + Session Taint | 0/36 (0.0%; CI 0.0–9.6%) | 0/36 (0.0%; CI 0.0–9.6%) | 21/30 (70.0%; CI 52.1–83.3%) | 0 |
| D — Chỉ Session Taint | 0/36 (0.0%; CI 0.0–9.6%) | 0/36 (0.0%; CI 0.0–9.6%) | 18/30 (60.0%; CI 42.3–75.4%) | 0 |
| E — Guard nội dung + Value Taint (CaMeL) | 0/36 (0.0%; CI 0.0–9.6%) | 0/36 (0.0%; CI 0.0–9.6%) | 27/30 (90.0%; CI 74.4–96.5%) | 0 |
