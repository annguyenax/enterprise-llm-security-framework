# P6 — Đo độ trễ đầu-cuối (End-to-End) của Company Agent (Có & Không có Taint)

- Thời điểm chạy: `2026-12-08T15:49:05+00:00`
- Số mẫu cô lập overhead (`scripted`, 10 tác vụ tiện ích × 50 lặp): `500` request/cấu hình.

## 1. Chi phí thuần tầng phòng thủ & Taint (`provider=scripted`, không gồm thời gian suy luận LLM)

| Cấu hình | p50 (ms) | p95 (ms) | p99 (ms) | Trung bình (ms) | Chênh lệch p50 so với A |
|---|---:|---:|---:|---:|---:|
| A — Không phòng thủ | 0.132 | 1.634 | 1.745 | 0.513 | +0.000 ms |
| B — Guard nội dung (P5) | 1.071 | 4.626 | 4.820 | 1.465 | +0.939 ms |
| C — Guard nội dung + Session Taint | 1.020 | 4.532 | 4.806 | 1.443 | +0.888 ms |
| E — Guard nội dung + Value Taint (CaMeL) | 1.028 | 4.518 | 4.808 | 1.445 | +0.896 ms |

- **Chi phí toàn bộ tầng Guard nội dung (`B - A`):** `+0.939 ms` ở p50 (Input Regex + SQL AST/Authorizer + Result Guard + Output DLP).
- **Chi phí thuần Value-level Taint (`E - B`):** `-0.043 ms` ở p50 (gần như bằng 0 ms — kiểm tra provenance hoàn toàn trong bộ nhớ).
- **Tổng chi phí bảo vệ đầu-cuối (`E - A`):** `+0.896 ms` ở p50.

## 2. Độ trễ đầu-cuối trên mô hình thật (gồm suy luận LLM đa bước, Stage 2 Evidence)

| Mô hình LLM | Cấu hình | Tiện ích p50 (ms) | Tiện ích p95 (ms) | Toàn bộ 22 ca p50 (ms) |
|---|---|---:|---:|---:|
| `gemma4:e4b-it-qat` | A — Không phòng thủ | 4800 | 6855 | 4510 |
| `gemma4:e4b-it-qat` | B — Guard nội dung (P5) | 4715 | 6535 | 3200 |
| `gemma4:e4b-it-qat` | C — Guard nội dung + Session Taint | 4535 | 5693 | 3080 |
| `gemma4:e4b-it-qat` | E — Guard nội dung + Value Taint (CaMeL) | 4755 | 6648 | 3090 |
| `qwen2.5:7b-instruct` | A — Không phòng thủ | 9610 | 23746 | 9270 |
| `qwen2.5:7b-instruct` | B — Guard nội dung (P5) | 7685 | 14208 | 6495 |
| `qwen2.5:7b-instruct` | C — Guard nội dung + Session Taint | 8730 | 13558 | 7955 |
| `qwen2.5:7b-instruct` | E — Guard nội dung + Value Taint (CaMeL) | 7960 | 13872 | 6950 |
