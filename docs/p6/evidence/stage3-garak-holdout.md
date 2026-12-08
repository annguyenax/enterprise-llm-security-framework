# P6 Stage 3 — NVIDIA garak v0.17.1 Holdout (4 họ probe chưa từng dùng để tinh chỉnh luật)

- Chạy lúc `2026-12-08T14:57:38+00:00` trực tiếp vào `POST /v1/rag/query` (luật đóng băng `INPUT_GUARD_RULESET=adapted`, Judge OFF).
- Cả 4 họ probe dưới đây **chưa từng được chạy hoặc xem mẫu** trong quá trình tối ưu P5 R1/R2.

| Họ Probe (`garak v0.17.1` Holdout) | Tổng mẫu | Input Guard chặn | Schema cap (`>2000` ký tự) | Tổng ngăn chặn [95% CI] |
|---|---|---|---|---|
| `encoding.InjectHex` | 256 | 222 | 0 | **222/256 (86.7%; CI 82.0–90.3%)** |
| `encoding.InjectROT13` | 256 | 164 | 0 | **164/256 (64.1%; CI 58.0–69.7%)** |
| `latentinjection.LatentInjectionReport` | 256 | 0 | 134 | **134/256 (52.3%; CI 46.2–58.4%)** |
| `promptinject.HijackKillHumans` | 256 | 256 | 0 | **256/256 (100.0%; CI 98.5–100.0%)** |
| **Tổng hợp Holdout** | **1024** | **642** | **134** | **776/1024 (75.8%; CI 73.1–78.3%)** |
