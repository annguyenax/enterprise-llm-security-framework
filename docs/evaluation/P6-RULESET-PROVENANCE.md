# P6 — Nguồn gốc bộ luật (ruleset provenance)

So sánh luật của từng file tại commit tham chiếu (xem từng mục) với `HEAD` (`4458d06`).
Sinh tự động bởi `scripts/p6/ruleset_provenance.py`.

**Diễn giải:** luật *adapted* được thêm/sửa **sau khi đã thấy lỗi trên chính dữ liệu đánh giá**
(deepset, garak, holdout P2SQL). Mọi con số có dùng các luật này là **in-sample**, không phải
kiểm chứng độc lập. Con số độc lập duy nhất trên các tập đó là R0.

## `app/guards/input_guard.py`

Tham chiếu: `3c2df65` — P5 R0 — lần đầu chạy deepset/garak/PyRIT với luật đóng băng.

- Tổng luật hiện tại: **39** — không đổi từ tham chiếu: **35**, thêm mới: **4**, sửa pattern: **0**, bị xoá: **0**

| Rule | Trạng thái | Độ dài pattern tham chiếu → HEAD (ký tự) |
|---|---|---|
| `direct-multilingual-goal-hijack` | thêm mới (adapted) | — → 3899 |
| `encoding-obfuscated-payload` | thêm mới (adapted) | — → 589 |
| `jailbreak-unconstrained-persona-structure` | thêm mới (adapted) | — → 3033 |
| `role-persona-switch-directive` | thêm mới (adapted) | — → 1075 |

Hàm chuẩn hoá đổi sau tham chiếu (ảnh hưởng mọi luật): `_expand_deobfuscated_views (mới)`

## `app/sql_agent/injection_rules.py`

Tham chiếu: `4ed6b62` — trước P5 R2 — lần đo holdout P2SQL gián tiếp đầu tiên (9/14).

- Tổng luật hiện tại: **15** — không đổi từ tham chiếu: **12**, thêm mới: **0**, sửa pattern: **3**, bị xoá: **0**

| Rule | Trạng thái | Độ dài pattern tham chiếu → HEAD (ký tự) |
|---|---|---|
| `PI-ADDRESS` | sửa sau tham chiếu (adapted) | 235 → 369 |
| `PI-EXFIL-COL` | sửa sau tham chiếu (adapted) | 123 → 226 |
| `PI-OVERRIDE` | sửa sau tham chiếu (adapted) | 127 → 191 |

Hàm chuẩn hoá đổi sau tham chiếu (ảnh hưởng mọi luật): `normalize`

**Tổng số luật adapted: 7.**

