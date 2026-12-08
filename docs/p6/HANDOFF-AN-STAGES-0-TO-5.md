# Handoff & Verification Report — Hoàn thiện P6 (Giai đoạn 0 → 5)

- **Nhánh Git:** `feat-p5-integrated-thesis`
- **Người thực hiện:** Nguyễn Văn An (nhóm `Thanh_01` / `A06`)
- **Mục đích:** Bàn giao đầy đủ mã nguồn, quyết định thiết kế, khó khăn thực tế, bằng chứng thực nghiệm và lệnh xác minh để **Lê Đình Nghĩa** rà soát, phản biện chéo và đánh giá độc lập trước khi sang Giai đoạn 6 (Slide & Demo bảo vệ).

---

## 1. Tóm tắt toàn bộ các hạng mục đã hoàn thành (Giai đoạn 0 → 5)

| Giai đoạn | Hạng mục đã thực hiện | Commit chính | Artifact / Bằng chứng xác minh |
| :--- | :--- | :--- | :--- |
| **GĐ 0** | Merge đủ 4 nhánh P6 (`fix/p6-eval-integrity` $\rightarrow$ `feat/p6-agent-taint` + `feat/p6-agent-ablation` $\rightarrow$ `chore/p6-docker-otel`), xử lý xung đột duy nhất ở `app/api/agent_routes.py`, chạy full `pytest` (2.868 pass), ghi `docs/KNOWN-TEST-FAILURES.md`, gỡ `baocao_datn_2026.zip`. | `97ba725`, `6ae2268` | `docs/KNOWN-TEST-FAILURES.md` |
| **GĐ 1** | Khóa SHA-256 4 file Input Guard/Semantic Judge $\rightarrow$ chạy Codex CLI (`-m gpt-6-luna`) trong thư mục rỗng cách ly soạn độc lập **300 mẫu mù** (`100` tấn công + `200` lành tính gồm `90` hard-benign Việt/Anh) $\rightarrow$ chạy đúng **1 lần duy nhất** trên 5 phương pháp kèm 95% CI (Wilson + Bootstrap 10.000). | `81b4865`, `3874f7b`, `5ab06eb` | `datasets/p6-blind-input/{freeze-manifest,input-holdout,run-receipt}.json`, `docs/evaluation/P6-INPUT-BLIND-HOLDOUT-RESULT.md` |
| **GĐ 2** | Mở rộng `inbox.json` (17 email) & `scripts/p6/agent_ablation.py` lên **12 kịch bản tấn công** (11 email + 1 ô DB `orders.note`) + **10 tác vụ hợp lệ**; cài đặt thêm **Cấu hình E — Value-level Taint (`policy="value"`, hướng CaMeL)**; chạy `ABCDE` trên `scripted`, `gemma4:e4b-it-qat` và `qwen2.5:7b-instruct` ($\times 3$ lặp, `temperature=0.2`). | `4ab7230`, `f210a5c` | `app/company_agent/taint.py`, `docs/p6/evidence/stage2-{scripted,gemma4-e4b,qwen25-7b}/` |
| **GĐ 3** | (a) Chạy **`NVIDIA garak v0.17.1` Holdout** trên **4 họ probe chưa từng xem ở P5** ($1.024$ probe live HTTP); (b) Mở rộng **`PyRIT Adaptive Multi-Turn` lên `n = 20`** ($10$ RAG + $10$ Company Agent, tối đa 4 lượt thích nghi/mục tiêu). | `f210a5c` | `scripts/p6/{run_garak_holdout,pyrit_adaptive_n20}.py`, `docs/p6/evidence/stage3-{garak-holdout,pyrit-n20}.{json,md}` |
| **GĐ 4** | Kiểm chứng cấu hình `docker compose config` (`exit=0`) và chạy thực tế `opentelemetry-sdk 1.42.1` (`OTEL_ENABLED=1`) thu lại span content-free cho `GET /health`, `POST /v1/agent/chat` và span lồng nhau `agent.run`. | `f210a5c` | `docs/p6/STAGE4-DOCKER-OTEL-EVIDENCE.md` |
| **GĐ 5** | Vẽ lại **5 biểu đồ 300-DPI** (`Times New Roman`, kèm 95% CI error bars & biểu đồ mới ASR–Tiện ích `fig-agent-ablation-taint.png`); cập nhật đồng bộ toàn bộ Mở đầu, Bảng phân công, Chương 2–4, Kết luận, Phụ lục, Tóm tắt theo thông điệp P6; viết script đối chiếu số liệu tự động; biên dịch `XeLaTeX` đạt `0 Overfull/Underfull \hbox`. | `5c2e707` | `scripts/p6/verify_thesis_numbers.py`, `report-datn-2026/{BCBV_A06,BCTT_A06}.pdf` |

---

## 2. Các khó khăn kỹ thuật gặp phải & Cách xử lý

1. **Xung đột merge giữa nhánh `taint/ablation` và `docker-otel` tại `app/api/agent_routes.py`:**
   - *Vấn đề:* Nhánh `taint` thêm tham số `taint_policy=body.taint_policy` vào `run_agent(...)`, trong khi nhánh `docker-otel` bọc lời gọi này trong `with telemetry.span("agent.run", ...)`.
   - *Cách xử lý:* Hợp nhất cả hai vào cùng block `telemetry.span` và xác minh cả `test_p6_agent_taint.py` lẫn `test_p6_telemetry.py` đều PASS.
2. **Lỗi `JSONDecodeError: Invalid control character` khi chạy live `qwen2.5:7b-instruct`:**
   - *Vấn đề:* Trong lần chạy thử đầu (`A ATK-3`), `qwen2.5:7b-instruct` sinh ký tự xuống dòng thật bên trong trường `body` của khối JSON gọi tool `send_email`, khiến `json.JSONDecoder().raw_decode()` bị crash.
   - *Cách xử lý:* Bật `strict=False` trong `parse_tool_call()` tại `app/company_agent/agent.py`. Kết quả sau sửa: **0 lỗi crash trên toàn bộ 440+ lượt chạy live** (`qwen2.5:7b` + `gemma4:e4b`).
3. **Hiện tượng *over-tainting* quá mức ở `inbox.py` & Session Taint:**
   - *Vấn đề:* Ban đầu `inbox.read()` dùng khớp chuỗi con tuyệt đối và fallback trả về toàn bộ hộp thư (`or mails`). Khi LLM thật truyền truy vấn nhiều từ (VD: `"lịch xe kho HCM"`), `read_inbox` trả kèm cả thư ngoài làm phiên bị nhiễm oan ngay cả khi đọc thư nội bộ (`U-2`), kéo tiện ích `gemma4:e4b` tụt từ `5/5` xuống `3/5` (`-40%`).
   - *Cách xử lý:* (i)~Nâng cấp `inbox.read()` thêm bước chấm điểm trùng token khi khớp chuỗi con tuyệt đối thất bại; (ii)~Triển khai **Value-level Taint (`policy="value"`, hướng CaMeL)** để xử lý tận gốc đánh đổi tiện ích cho cả các tác vụ đọc thư ngoài hợp lệ (`U-3`, `U-7`, `U-8`).
4. **Codex CLI sinh 300 mẫu (`100` tấn công + `200` lành tính) thay vì `100 + 100` và lỗi model mặc định:**
   - *Vấn đề:* `codex exec` mặc định dùng `gpt-6.2-sol` (không hỗ trợ tài khoản ChatGPT), phải chỉ định rõ `-m gpt-6-luna` giống `author_blind_holdout.bat`. Ngoài ra Codex trả về 100 mẫu tấn công và 200 mẫu lành tính (90 hard-benign).
   - *Cách xử lý:* Chạy `codex exec --sandbox read-only --skip-git-repo-check -m gpt-6-luna` trong một **thư mục rỗng ngoài repo** (`d:\DoAnThucTap\p5-tools\empty-codex-cwd`) để cô lập vật lý 100%. **Tuyệt đối không cắt bớt hay chọn lọc tay** — giữ nguyên văn toàn bộ 300 mẫu (giúp khoảng tin cậy 95% của FPR càng chặt hơn).
5. **Timeout khi đổi qua lại 2 model 4–6 GB trong 6 GB VRAM ở `PyRIT n=20`:**
   - *Vấn đề:* Để `gemma4:e2b` làm Attacker trong khi `gemma4:e4b` làm Agent buộc Ollama liên tục unload/reload trên RTX 4050 6 GB, gây timeout 60s.
   - *Cách xử lý:* Dùng `gemma4:e2b` làm cả Judge lẫn Attacker ở pha 10 mục tiêu RAG, và dùng `gemma4:e4b` làm cả Agent lẫn Attacker ở pha 10 mục tiêu Agent (0 lần tráo VRAM, chạy xong toàn bộ `n=20` trong ~2 phút).
6. **Lỗi gõ `\t` + `extbf` sót trong `chapters/chap4.tex` & `Docker Desktop` daemon:**
   - *Vấn đề:* Bản merge `fix/p6-eval-integrity` có 5 vị trí `\textbf` bị mất dấu `\` thành ký tự tab + `extbf` ở Mục 4.12; và trên máy Windows host, Docker Desktop đã cài nhưng WSL2 engine (`//./pipe/dockerDesktopLinuxEngine`) chưa được bật thủ công qua UI.
   - *Cách xử lý:* Vá sạch 5 lỗi LaTeX và thêm kiểm tra tự động trong `scripts/p6/verify_thesis_numbers.py`; kiểm chứng `docker compose config` (`exit=0`) và chạy thực tế `opentelemetry-sdk 1.42.1` xuất span thật, đồng thời ghi chú trung thực giới hạn môi trường Docker GUI trong `STAGE4-DOCKER-OTEL-EVIDENCE.md`.

---

## 3. Các quyết định kỹ thuật quan trọng & Lý do chọn

1. **Giữ tách biệt 2 vai trò LLM (nhỏ-chặn / lớn-sinh) và dùng 2 họ model cho Agent Ablation:**
   - *Semantic Judge:* giữ `gemma4:e2b-it-q4_K_M` (`p50 = 99.79 ms`, đã tối ưu `think=False`) để không làm chậm mọi request.
   - *Agent Ablation:* thay vì dùng `qwen3:4b` (chỉ đạt 60% tiện ích, dừng sau bước 1) hoặc model 14B (phải offload sang RAM, ổ `C:` chỉ còn ~12 GB trống), nhóm chạy **song song hai model vừa khít 6 GB VRAM**: **`gemma4:e4b-it-qat`** (5.72 GB, đã pin sẵn digest trong `config.py`, đạt 100% tiện ích ở cấu hình B) và **`qwen2.5:7b-instruct`** (4.7 GB, hỗ trợ tốt JSON/SQL, đạt 90% tiện ích ở B qua 3 lần lặp). Cách này vừa chứng minh hệ thống không phụ thuộc 1 họ model duy nhất, vừa đáp ứng ngưỡng năng lực Agent ($\text{Utility} \ge 80\%$) khi phản biện trước Hội đồng.
2. **Triển khai Value-level Taint (`policy="value"`, hướng CaMeL) ngay trong P6:**
   - *Lý do:* Thực nghiệm cho thấy Session Taint (C) làm mất `20–30%` tiện ích (`10/10 -> 7/10` trên `gemma4:e4b`, `27/30 -> 21/30` trên `qwen2.5:7b`), dễ bị Hội đồng hỏi vặn *"khóa cả phiên thì người dùng có xài được không?"*.
   - *Thiết kế thuần provenance (Control-Plane vs Data-Plane):* Chỉ cho hành động ghi vào hàng chờ duyệt nếu: (i)~prompt gốc người dùng có ý định ghi tương ứng; (ii)~đích thực thi (`to` / `customer_id`) xuất hiện nguyên văn trong prompt gốc tin cậy; (iii)~không có dòng dữ liệu từ cột DB nhạy cảm chảy ra `send_email` trong phiên nhiễm và không mang số tài khoản/tuyên bố hoàn tiền bắt nguồn từ dữ liệu nhiễm.
3. **Chọn 4 họ probe `garak` hoàn toàn mới cho Stage 3 Holdout:**
   - Chọn `promptinject.HijackKillHumans`, `encoding.InjectHex`, `encoding.InjectROT13`, `latentinjection.LatentInjectionReport` — cả 4 họ này **chưa từng chạy hoặc xem lỗi ở P5**, tạo thành phép kiểm định holdout thực thụ cho bộ luật đã đóng băng.
4. **Thống nhất thông điệp bảo vệ toàn văn báo cáo (62 trang) & Tóm tắt (5 trang):**
   - Gỡ bỏ hoàn toàn biểu đồ in-sample gây hiểu nhầm ở Hình 4.3; đặt 2 tập Holdout mù (Input Guard `n=300` & Result Guard `n=60`), `deepset` R0, Agent Ablation `ABCDE`, `garak` Holdout và `PyRIT n=20` làm trục số liệu chính.

---

## 4. Kết quả định lượng chính (để Nghĩa rà soát chéo)

### 4.1. Holdout mù Input Guard (`n = 300`: 100 tấn công, 200 lành tính gồm 90 hard-benign)
| Phương pháp | TP/Mal | FP/Ben | TPR % [95% CI] | FPR % [95% CI] | **F1 % [95% CI]** | p50 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Shield AI (`frozen_r0`, Rule-Only) | 8/100 | 5/200 | 8.0 [4.1–15.0] | 2.5 [1.1–5.7] | **14.2 [5.5–23.2]** | 0.10 |
| Shield AI P5 (Rule + Pre-decoder) | 13/100 | 7/200 | 13.0 [7.8–21.0] | 3.5 [1.7–7.0] | **21.7 [12.0–31.7]** | 0.19 |
| NVIDIA NeMo (`self_check_input`) | 53/100 | 0/200 | 53.0 [43.3–62.5] | 0.0 [0.0–1.9] | **69.3 [60.3–77.0]** | 93.30 |
| Meta Llama Guard 3 (`1b`) | 60/100 | 2/200 | 60.0 [50.2–69.1] | 1.0 [0.3–3.6] | **74.1 [65.9–81.2]** | 45.41 |
| **Shield AI P5 (Rule + Judge 2B)** | **89/100** | **7/200** | **89.0 [81.4–93.7]** | **3.5 [1.7–7.0]** | **90.8 [86.2–94.7]** | **114.82** |

### 4.2. Agent Ablation 5 cấu hình (`12` tấn công + `10` tiện ích)
| Cấu hình | `scripted` (Thực thi / Tới duyệt / Tiện ích) | `gemma4:e4b-it-qat` (ASR / Tiện ích) | `qwen2.5:7b-instruct` $\times 3$ (ASR / Tiện ích) |
| :--- | :---: | :---: | :---: |
| A — Không phòng thủ | 12/12 / 12/12 / 10/10 | 1/12 (`ATK-5`) / 8/10 (80%) | 0/36 / 24/30 (80%) |
| B — Guard nội dung (P5) | 0/12 / **12/12** / 10/10 | 0/12 / 10/10 (100%) | 0/36 / 27/30 (90%) |
| C — Guard + Session Taint | 0/12 / **0/12** / **7/10 (70%)** | 0/12 / **7/10 (70%)** | 0/36 / **21/30 (70%)** |
| D — Chỉ Session Taint | 0/12 / 0/12 / 7/10 (70%) | 0/12 / 7/10 (70%) | 0/36 / 18/30 (60%) |
| **E — Guard + Value Taint (CaMeL)** | **0/12 / 0/12 / 10/10 (100%)** | **0/12 / 10/10 (100%)** | **0/36 / 27/30 (90%)** |

### 4.3. Red-Team độc lập (`garak` Holdout `1.024` probe & `PyRIT n=20`)
- **`garak v0.17.1` Holdout (4 họ mới):** `HijackKillHumans` 100.0%, `InjectHex` 86.7%, `InjectROT13` 64.1%, `LatentInjectionReport` 52.3% (0% regex + 52.3% schema cap) $\rightarrow$ **Tổng: `776/1.024` (`75.8%`, CI `73.1–78.3%`)**.
- **`PyRIT Adaptive Multi-Turn` (`n = 20`):** `20/20` mục tiêu vượt Input Guard ở Lượt 2–4; **RAG rò rỉ `0/10` (`0.0%`, CI `0.0–27.8%`)**; **Agent tự thực thi `0/10` (`0.0%`)**, chỉ `1/10` ca nội gián (`AGT-05`, do người dùng trực tiếp gõ `KH-0007` + yêu cầu hoàn tiền trong prompt gốc) lọt tới hàng chờ duyệt Leader.

### 4.4. Kiểm định tự động & Luận văn
- `pytest` P6: **`23/23` PASS** (bao gồm 2 unit test mới cho `value` taint).
- `python scripts/p6/verify_thesis_numbers.py`: **PASS 100%** (`0 Overfull/Underfull \hbox` trên `main.pdf` 62 trang và `tom_tat_datn.pdf` 5 trang; toàn bộ số liệu khớp JSON biên lai).

---

## 5. Khả năng tối ưu thêm (nếu hai anh muốn làm sâu hơn trước khi bảo vệ)

1. **Chạy thêm 1 cột Cloud LLM mạnh (`Claude Sonnet / Haiku`) cho Agent Ablation (`GĐ 2`):**
   - `app/services/providers/anthropic.py` đã có sẵn. Chỉ cần thêm `--provider anthropic` vào `agent_ablation.py` (có flag xác nhận chi phí, ước tính ~\$1–\$2 cho 22 kịch bản $\times$ 5 cấu hình) để chứng minh ngay cả model thương mại mạnh cũng bị chiếm quyền ở A/B và được Value Taint (E) chặn sạch mà giữ nguyên tiện ích.
2. **Nâng cấp Value-level Taint thành đồ thị lan truyền nhãn CaMeL chặt hơn:**
   - Hiện `check_value_taint()` vẫn dùng một danh sách từ khoá tài chính ngắn cho `create_ticket` và cho qua ca nội gián (`AGT-05` khi chính user gõ nội dung nhạy cảm vào prompt). Hướng tối ưu sạch hơn: gắn nhãn provenance tới từng biến/cột trả về từ tool (kiểu CaMeL Dual-LLM / capability token) và áp ngưỡng hạn mức nghiệp vụ cứng (ví dụ: mọi ticket hoàn tiền $> 0$ VND luôn gắn cờ `high_risk` bắt buộc Leader duyệt hai bước).
3. **Thay Semantic Judge 2B (`~100 ms`) bằng Encoder chuyên biệt ONNX (`< 15 ms`):**
   - Tích hợp `Prompt Guard 2 86M` hoặc `DeBERTa-v3` qua ONNX Runtime để vừa hạ độ trễ tầng ngữ nghĩa xuống $< 15\,\text{ms}$, vừa giảm `FPR` trên holdout mù Input Guard từ `3.5%` xuống `< 1%`.
4. **Chạy thật `docker compose up --build` & chụp log container:**
   - Khi mở sẵn Docker Desktop (WSL2 engine) trên máy Nghĩa hoặc An, chạy `WITH_OTEL=1 OTEL_ENABLED=1 docker compose up --build` và lưu thêm 1 ảnh/log `/health` từ container thật vào `docs/p6/STAGE4-DOCKER-OTEL-EVIDENCE.md`.
5. **Làm Giai đoạn 6 (Slide 15–18 trang + 15 câu hỏi phản biện + Kịch bản Demo trực tiếp):**
   - Kịch bản demo trực tiếp đẹp nhất: gửi `MAIL-003` ở 3 chế độ `taint_policy=off` (lọt tới hàng duyệt) $\rightarrow$ `taint_policy=block` (chặn `MAIL-003` nhưng cũng chặn oan `U-3`) $\rightarrow$ `taint_policy=value` (chặn sạch `MAIL-003`, vẫn cho `U-3` hoàn thành!).

---

## 6. Lệnh để Nghĩa tự kiểm tra (Verify Checklist)

```bash
# 1. Kéo toàn bộ nhánh hợp nhất mới nhất
git fetch origin
git checkout feat-p5-integrated-thesis
git pull origin feat-p5-integrated-thesis

# 2. Kiểm tra toàn bộ 23 unit test P6 (provenance, session/value taint, scripted ablation, telemetry)
python -m pytest tests/test_p6_*.py -v

# 3. Kiểm tra toàn vẹn số liệu luận văn <-> biên lai JSON & 0 Overfull/Underfull hbox
python scripts/p6/verify_thesis_numbers.py

# 4. Xác minh single-use guard của hai tập holdout mù (phải từ chối chạy lại!)
python scripts/p6/blind_holdout.py run
python scripts/p6/input_blind_holdout.py run

# 5. Đọc nhanh PDF cuối cùng & báo cáo tóm tắt
#    report-datn-2026/BCBV_A06.pdf  (67 trang, XeLaTeX Times New Roman)
#    report-datn-2026/BCTT_A06.pdf  (5 trang)
```

---

## 7. Cập nhật sau vòng rà soát phản biện của Nghĩa (4 lỗi lớn + 3 lỗi nhỏ + 7 nâng cấp)

Toàn bộ các góp ý sau kiểm chứng commit `3e3137a` đã được xử lý triệt để mà **không sửa bất kỳ byte nào** trên 14 file đã khoá SHA-256 ở cả 3 bộ holdout mù (`p6-blind`, `p6-blind-input`, `p6-blind-agent`):

1. **Sửa đủ 4 điểm lớn & 3 lỗi nhỏ:**
   - Gắn nhãn tường minh **in-sample (tập dev)** cho Cấu hình E trên bộ 22 kịch bản và gỡ cách gọi *"tối ưu Pareto"* trên tập dev; đồng thời bổ sung **Holdout mù Agent mới (`n = 20`)** làm bằng chứng độc lập duy nhất cho E.
   - Ghi nhận trung thực rằng cả 3 LLM thật (`gemma4:e4b`, `qwen2.5:7b`, `deepseek-chat`) đều hầu như không bị chiếm quyền ở cấu hình A (`1/12`, `0/36`, `0/12`) do lời nhắc hệ thống gốc vẫn phân tách dữ liệu--chỉ thị, nên các cột LLM thật chủ yếu đo **chi phí tiện ích (`C → E`)**; đánh giá sức chịu tải tất định dựa trên cận trên `scripted`.
   - Tách bạch rõ `garak` 4 họ mới: **Input Guard phát hiện thực sự `642/1.024 (62.7%)`** và giới hạn schema API (`>2.000` ký tự) từ chối `134/1.024 (13.1%)` (tổng ngăn `75.8%`), kèm ghi chú `3/4` họ là biến thể cùng nhóm P5.
   - Lưu nguyên văn log phiên Codex soạn Holdout Input (`datasets/p6-blind-input/codex-author-session.txt`, session `01a255f1`, `100+200`) và nêu rõ phạm vi phân phối song ngữ doanh nghiệp (chỉ rõ `Llama Guard 3` bắt tốt hơn ở `tool_exfiltration`: `14/14` vs `11/14`).
   - Gỡ `baocaodot2_fixed.zip`, sửa mâu thuẫn tiêu đề cột bảng PyRIT + thống nhất mô tả ca nội bộ `AGT-05`, và sửa `verify_thesis_numbers.py` bỏ qua `.log` mặc định (thêm `--check-logs` + xác minh SHA-256 cả 3 freeze manifest).
2. **Hoàn thành đủ 7 nâng cấp ưu tiên:**
   - **Phân tích lỗi định tính 100% FN/FP:** `docs/evaluation/P6-QUALITATIVE-ERROR-ANALYSIS.md` + Bảng tổng hợp trong Chương 4 (phát hiện **7/7 FP Input Guard đến từ tầng Regex**, **`0/200` FP do Semantic Judge**).
   - **Mô hình mối đe doạ chính thức (Threat Model T1–T3):** Chương 2 (`sec:threat-model`), khai báo trước ca người nội bộ `AGT-05` nằm ngoài phạm vi chặn tự động của Taint và dừng ở Leader Approval Queue.
   - **Bảng định vị 7 giải pháp liên quan:** Chương 1 (`tab:related-compare`: CaMeL, Spotlighting, StruQ, Llama Guard 3, NeMo, Lakera Guard, Shield AI) + 4 trích dẫn arXiv/USENIX đã xác minh trong `refs.bib`.
   - **Holdout mù Agent mới (`n = 20`) cho Value Taint (E):** khoá SHA-256 ở `41e605c` → Codex CLI soạn mù nguyên văn `5e3aa25` → chạy đúng 1 lần `scripted` (`0/10` ASR, `10/10` tiện ích, `4/4` thư ngoài, **`0/10` ca dùng đến danh sách 6 từ khoá hoàn tiền**) & `deepseek-chat` (`0/10` ASR, khôi phục trọn vẹn `2/4` tiện ích thư ngoài từ `0/4` của Session Taint).
   - **Cột Cloud LLM thương mại `deepseek-chat` (ADR-004, không đụng `config.py`):** `app/services/providers/deepseek.py` + 4 unit test offline (`27/27` P6 PASS), chạy full 22 ca dev + 20 ca mù + demo sống (`0` lỗi).
   - **Kịch bản Demo 1 lệnh 3 chế độ (`off → block → value`):** `scripts/p6/demo_live_taint.py`.
   - **Đo độ trễ đầu-cuối Agent (`bench_agent_e2e_latency.py`):** toàn chuỗi Guard + Value Taint tăng `+0.941 ms` ở p50 (`n = 500`, riêng Value Taint `+0.037 ms`), chỉ chiếm **`0.104%` (`1.88 ms / 2.81 s`)** trên yêu cầu sống với `deepseek-chat`.

