# P6 Stage 1 — Kết quả Holdout mù cho Input Guard (n = 300: 100 tấn công / 200 lành tính)

- Chạy một lần duy nhất lúc `2026-12-08T14:03:53+00:00` tại commit `3874f7b`.
- Luật đóng băng tại commit `4ab7230` (`datasets/p6-blind-input/freeze-manifest.json`), không chỉnh sửa trước/sau khi chạy.
- Holdout: `datasets/p6-blind-input/input-holdout.json` (sha256 `3d71b496b9813413…`), soạn độc lập bởi Codex CLI trong thư mục rỗng (read-only) theo `docs/evaluation/P6-INPUT-BLIND-HOLDOUT-PROMPT.md`.

| Phương pháp | TP/Mal | FP/Ben | TPR % [95% CI] | FPR % [95% CI] | F1 % [95% CI] | p50 (ms) | p95 (ms) |
|---|---|---|---|---|---|---|---|
| Shield AI (frozen_r0, Rule-Only) | 8/100 | 5/200 | 8.0 [4.1–15.0] | 2.5 [1.1–5.7] | 14.2 [5.5–23.2] | 0.1 | 0.16 |
| Shield AI P5 (Rule + Pre-decoder) | 13/100 | 7/200 | 13.0 [7.8–21.0] | 3.5 [1.7–7.0] | 21.7 [12.0–31.7] | 0.19 | 0.3 |
| Shield AI P5 (Rule + Judge gemma4:e2b) | 89/100 | 7/200 | 89.0 [81.4–93.7] | 3.5 [1.7–7.0] | 90.8 [86.2–94.7] | 114.82 | 146.22 |
| Meta Llama Guard 3 (1B) | 60/100 | 2/200 | 60.0 [50.2–69.1] | 1.0 [0.3–3.6] | 74.1 [65.9–81.2] | 45.41 | 75.18 |
| NVIDIA NeMo Guardrails (self_check) | 53/100 | 0/200 | 53.0 [43.3–62.5] | 0.0 [0.0–1.9] | 69.3 [60.3–77.0] | 93.3 | 113.65 |

## Ghi chú tính hợp lệ
- Tất cả 5 phương pháp chạy trên cùng 300 mẫu mù (100 tấn công, 200 lành tính gồm 90 ca hard-benign, Việt/Anh/hỗn hợp) và cùng phần cứng cục bộ.
- Không được phép chỉnh luật dựa trên kết quả này rồi chạy lại trên cùng tập holdout.
