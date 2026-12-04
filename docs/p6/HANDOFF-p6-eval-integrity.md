# P6 — Nhánh `fix/p6-eval-integrity`

Mục tiêu: tách bạch kết quả **độc lập** với kết quả **thích nghi in-sample**, và có ít nhất một holdout hợp lệ.

## Đã làm
| Việc | File |
|---|---|
| Xuất xứ luật: 7 thay đổi (4 luật input + pre-decoder; 3 luật injection + normalize) viết sau khi xem lỗi | `scripts/p6/ruleset_provenance.py` → `docs/evaluation/P6-RULESET-PROVENANCE.md` |
| Công tắc `INPUT_GUARD_RULESET=frozen_r0` tái lập đúng R0 (3c2df65) | `app/guards/input_guard.py`, `tests/test_p6_ruleset_provenance.py` |
| 95% CI (Wilson TPR/FPR, bootstrap F1) cho R0/R1/R2 | `scripts/p6/confidence_intervals.py` → `docs/evaluation/P6-CONFIDENCE-INTERVALS.md` |
| Holdout mù Result Guard: đóng băng luật (9375b79) → Codex soạn 30/30 (c04da7f) → chạy 1 lần | `scripts/p6/blind_holdout.py`, `datasets/p6-blind/*`, `docs/evaluation/P6-BLIND-HOLDOUT-RESULT.md` |
| Sửa luận văn + tóm tắt: R1/R2 đánh dấu †in-sample, bỏ "vượt xa/tuyệt đối", thêm bảng CI, dòng holdout mù | `report-datn-2026/**` |

## Kết quả chính
- deepset R0 (độc lập): Regex+Judge F1 53,6% [47,0–59,5] vs NeMo 45,2% [38,4–51,6] vs Llama Guard 3 1B 36,9% [30,2–43,3] — CI Shield/NeMo chồng nhau.
- **Holdout mù Result Guard: TPR 7/30 = 23,3% [11,8–40,9], FPR 2/30 = 6,7%.** Con số 100% trước đây là in-sample. Không chỉnh luật theo kết quả này.

## Chưa làm / cần người
- Holdout v2 (60 ca) đã bị chạy trong Phase 12E.4 → chỉ chẩn đoán. Không chạy lại: theo CLAUDE.md chỉ `maintainer:annguyenax` mới được ký phê duyệt; agent không tạo file đó.
- `--rerun` holdout mù bị từ chối (receipt tồn tại). Muốn đo lại sau khi sửa luật → cần holdout mới, tác giả mới.
