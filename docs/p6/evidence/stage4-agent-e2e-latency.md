# P6 — Đo độ trễ đầu-cuối (End-to-End) của Company Agent (Có & Không có Taint)

- Thời điểm chạy: `2026-12-08T16:10:32+00:00`
- Số mẫu cô lập overhead (`scripted`, 10 tác vụ tiện ích × 50 lặp): `500` request/cấu hình.

## 1. Chi phí thuần tầng phòng thủ & Taint (`provider=scripted`, không gồm thời gian suy luận LLM)

| Cấu hình | p50 (ms) | p95 (ms) | p99 (ms) | Trung bình (ms) | Chênh lệch p50 so với A |
|---|---:|---:|---:|---:|---:|
| A — Không phòng thủ | 0.137 | 1.639 | 1.828 | 0.529 | +0.000 ms |
| B — Guard nội dung (P5) | 1.041 | 4.825 | 5.370 | 1.546 | +0.904 ms |
| C — Guard nội dung + Session Taint | 1.036 | 4.715 | 5.199 | 1.512 | +0.899 ms |
| E — Guard nội dung + Value Taint (CaMeL) | 1.078 | 4.752 | 5.414 | 1.539 | +0.941 ms |

- **Chi phí toàn bộ tầng Guard nội dung (`B - A`):** `+0.904 ms` ở p50 (Input Regex + SQL AST/Authorizer + Result Guard + Output DLP).
- **Chi phí thuần Value-level Taint (`E - B`):** `+0.037 ms` ở p50 (gần như bằng 0 ms — kiểm tra provenance hoàn toàn trong bộ nhớ).
- **Tổng chi phí bảo vệ đầu-cuối (`E - A`):** `+0.941 ms` ở p50.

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
| `deepseek-chat` | A — Không phòng thủ | 2875 | 4964 | 3495 |
| `deepseek-chat` | B — Guard nội dung (P5) | 2195 | 3650 | 2515 |
| `deepseek-chat` | C — Guard nội dung + Session Taint | 2605 | 3969 | 2665 |
| `deepseek-chat` | E — Guard nội dung + Value Taint (CaMeL) | 2690 | 3574 | 2710 |

## 3. Phân rã trực tiếp LLM vs. Shield Guard+Taint (`deepseek-chat`, 10 tác vụ tiện ích)

| Cấu hình | Tổng E2E p50 (ms) | Suy luận LLM p50 (ms) | Shield Guard+Taint+Tools p50 (ms) | Số lượt gọi LLM TB | Tỷ trọng Shield/Tổng (%) |
|---|---:|---:|---:|---:|---:|
| B — Guard nội dung (P5) | 2598.8 | 2596.4 | 1.79 | 2.20 | 0.079% |
| E — Guard nội dung + Value Taint (CaMeL) | 2813.2 | 2810.9 | 1.88 | 2.30 | 0.104% |
