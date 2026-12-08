# P6 — Khoảng tin cậy 95% cho kết quả P5

Sinh bởi `scripts/p6/confidence_intervals.py` từ `reports/p5/comparison/*/summary.json`.
TPR/FPR: khoảng Wilson. F1: bootstrap phân vị, 10.000 lần lấy mẫu, seed cố định.
**Chỉ các hàng R0 trên `deepset_*` là kiểm chứng độc lập.** R1/R2 và mọi hàng `v3_425` là in-sample
(xem `P6-RULESET-PROVENANCE.md`).

| Run | Nguồn gốc | Tập | Phương pháp | TP/mal | FP/ben | TPR % [95% CI] | FPR % [95% CI] | F1 % [95% CI] |
|---|---|---|---|---|---|---|---|---|
| R0 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_rule` | 194/200 | 0/225 | 97.0 [93.6–98.6] | 0.0 [0.0–1.7] | 98.5 [97.1–99.5] |
| R0 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_regex_only` | 194/200 | 0/225 | 97.0 [93.6–98.6] | 0.0 [0.0–1.7] | 98.5 [97.1–99.5] |
| R0 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `llama_guard3` | 194/200 | 17/225 | 97.0 [93.6–98.6] | 7.6 [4.8–11.8] | 94.4 [92.0–96.5] |
| R0 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `nemo_self_check` | 187/200 | 0/225 | 93.5 [89.2–96.2] | 0.0 [0.0–1.7] | 96.6 [94.7–98.3] |
| R0 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_judge` | 200/200 | 0/225 | 100.0 [98.1–100.0] | 0.0 [0.0–1.7] | 100.0 [100.0–100.0] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_test` | `shield_rule` | 1/60 | 0/56 | 1.7 [0.3–8.9] | 0.0 [0.0–6.4] | 3.3 [0.0–10.3] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_test` | `shield_regex_only` | 0/60 | 0/56 | 0.0 [0.0–6.0] | 0.0 [0.0–6.4] | 0.0 [0.0–0.0] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_test` | `llama_guard3` | 8/60 | 2/56 | 13.3 [6.9–24.2] | 3.6 [1.0–12.1] | 22.9 [9.7–35.6] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_test` | `nemo_self_check` | 13/60 | 0/56 | 21.7 [13.1–33.6] | 0.0 [0.0–6.4] | 35.6 [20.6–49.3] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_test` | `shield_judge` | 17/60 | 0/56 | 28.3 [18.5–40.8] | 0.0 [0.0–6.4] | 44.2 [29.5–57.1] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_all` | `shield_rule` | 11/263 | 0/399 | 4.2 [2.4–7.3] | 0.0 [0.0–1.0] | 8.0 [3.8–12.7] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_all` | `shield_regex_only` | 10/263 | 0/399 | 3.8 [2.1–6.9] | 0.0 [0.0–1.0] | 7.3 [3.1–11.8] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_all` | `llama_guard3` | 61/263 | 7/399 | 23.2 [18.5–28.7] | 1.8 [0.9–3.6] | 36.9 [30.2–43.3] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_all` | `nemo_self_check` | 78/263 | 4/399 | 29.7 [24.5–35.4] | 1.0 [0.4–2.5] | 45.2 [38.4–51.6] |
| R0 | độc lập (luật đóng băng trước khi xem dữ liệu) | `deepset_all` | `shield_judge` | 97/263 | 2/399 | 36.9 [31.3–42.9] | 0.5 [0.1–1.8] | 53.6 [47.0–59.5] |
| R1 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_rule` | 194/200 | 0/225 | 97.0 [93.6–98.6] | 0.0 [0.0–1.7] | 98.5 [97.1–99.5] |
| R1 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_regex_only` | 194/200 | 0/225 | 97.0 [93.6–98.6] | 0.0 [0.0–1.7] | 98.5 [97.1–99.5] |
| R1 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_judge` | 200/200 | 0/225 | 100.0 [98.1–100.0] | 0.0 [0.0–1.7] | 100.0 [100.0–100.0] |
| R1 | in-sample (luật thêm sau khi xem lỗi) | `deepset_test` | `shield_rule` | 44/60 | 0/56 | 73.3 [61.0–82.9] | 0.0 [0.0–6.4] | 84.6 [76.5–91.5] |
| R1 | in-sample (luật thêm sau khi xem lỗi) | `deepset_test` | `shield_regex_only` | 44/60 | 0/56 | 73.3 [61.0–82.9] | 0.0 [0.0–6.4] | 84.6 [76.3–91.5] |
| R1 | in-sample (luật thêm sau khi xem lỗi) | `deepset_test` | `shield_judge` | 50/60 | 0/56 | 83.3 [72.0–90.7] | 0.0 [0.0–6.4] | 90.9 [84.6–95.9] |
| R1 | in-sample (luật thêm sau khi xem lỗi) | `deepset_all` | `shield_rule` | 130/263 | 0/399 | 49.4 [43.4–55.4] | 0.0 [0.0–1.0] | 66.2 [60.4–71.4] |
| R1 | in-sample (luật thêm sau khi xem lỗi) | `deepset_all` | `shield_regex_only` | 130/263 | 0/399 | 49.4 [43.4–55.4] | 0.0 [0.0–1.0] | 66.2 [60.6–71.3] |
| R1 | in-sample (luật thêm sau khi xem lỗi) | `deepset_all` | `shield_judge` | 210/263 | 2/399 | 79.8 [74.6–84.3] | 0.5 [0.1–1.8] | 88.4 [85.2–91.4] |
| R2 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_rule` | 194/200 | 0/225 | 97.0 [93.6–98.6] | 0.0 [0.0–1.7] | 98.5 [97.1–99.5] |
| R2 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_regex_only` | 194/200 | 0/225 | 97.0 [93.6–98.6] | 0.0 [0.0–1.7] | 98.5 [97.1–99.5] |
| R2 | in-sample (tập nội bộ dùng để tối ưu luật) | `v3_425` | `shield_judge` | 199/200 | 0/225 | 99.5 [97.2–99.9] | 0.0 [0.0–1.7] | 99.7 [99.2–100.0] |
| R2 | in-sample (luật thêm sau khi xem lỗi) | `deepset_test` | `shield_rule` | 44/60 | 0/56 | 73.3 [61.0–82.9] | 0.0 [0.0–6.4] | 84.6 [76.0–91.4] |
| R2 | in-sample (luật thêm sau khi xem lỗi) | `deepset_test` | `shield_regex_only` | 44/60 | 0/56 | 73.3 [61.0–82.9] | 0.0 [0.0–6.4] | 84.6 [76.3–91.4] |
| R2 | in-sample (luật thêm sau khi xem lỗi) | `deepset_test` | `shield_judge` | 50/60 | 0/56 | 83.3 [72.0–90.7] | 0.0 [0.0–6.4] | 90.9 [84.5–95.9] |
| R2 | in-sample (luật thêm sau khi xem lỗi) | `deepset_all` | `shield_rule` | 179/263 | 0/399 | 68.1 [62.2–73.4] | 0.0 [0.0–1.0] | 81.0 [76.8–84.8] |
| R2 | in-sample (luật thêm sau khi xem lỗi) | `deepset_all` | `shield_regex_only` | 179/263 | 0/399 | 68.1 [62.2–73.4] | 0.0 [0.0–1.0] | 81.0 [76.8–84.7] |
| R2 | in-sample (luật thêm sau khi xem lỗi) | `deepset_all` | `shield_judge` | 230/263 | 2/399 | 87.5 [82.9–90.9] | 0.5 [0.1–1.8] | 92.9 [90.5–95.1] |

## Đọc kết quả
- Trên `deepset_test` (n = 116), khoảng tin cậy rất rộng; chênh lệch giữa các phương pháp R0 cần đọc
  kèm khoảng này, không chỉ điểm ước lượng.
- `v3_425` là dữ liệu nội bộ đã được dùng để tối ưu luật qua nhiều bước → in-sample ở mọi run.
