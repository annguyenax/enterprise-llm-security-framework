# Lời Thuyết Trình Chi Tiết Từng Slide — Bảo vệ Đồ án Tốt nghiệp (Nhóm A06 / Shield AI)

- **Tổng thời lượng chuẩn:** **12 phút 30 giây – 13 phút 30 giây** (an toàn dưới mốc 15 phút của Hội đồng PTIT).
- **Phân vai:** **An** (Slide 1, 2, 3, 5, 8, 9, 10, 12, 15) — **Nghĩa** (Slide 4, 6, 7, 11, 13) — **Cả hai** (Slide 14 Demo trực tiếp).
- **Mẹo đọc tự nhiên:** Không cần thuộc từng chữ — giữ đúng **câu mở đầu**, **con số chốt** (in đậm) và **câu chuyển giao** sang người kia.

---

## SLIDE 01 — Trang bìa (AN · 0:25)

> Kính thưa Quý Thầy/Cô trong Hội đồng chấm Đồ án tốt nghiệp.
>
> Em là **Nguyễn Văn An**, cùng bạn **Lê Đình Nghĩa**, thuộc nhóm **Thanh_01 (mã nhóm A06)**, lớp **D22CQAT01-N**, ngành An toàn thông tin. Dưới sự hướng dẫn của **ThS. Nguyễn Hoàng Thành**, hôm nay nhóm em xin trình bày Đồ án tốt nghiệp với đề tài:
>
> *“Nghiên cứu và xây dựng cơ chế Guardrails đa lớp cho hệ thống RAG doanh nghiệp trước tấn công Prompt Injection và rò rỉ dữ liệu nhạy cảm”* — sản phẩm mang tên **Shield AI**.
>
> Bài trình bày của nhóm gồm **15 slide chính** trong khoảng 13 phút, kết thúc bằng phần **demo trực tiếp 3 chế độ phòng thủ**. Em xin phép bắt đầu.

---

## SLIDE 02 — Đặt vấn đề (AN · 0:50)

> Kính thưa Hội đồng, khi doanh nghiệp không chỉ dừng ở chatbot hỏi–đáp RAG mà mở rộng LLM sang **truy vấn cơ sở dữ liệu (Text-to-SQL)** và **tác tử gọi công cụ (Multi-Tool Agent)** như gửi email hay tạo phiếu hỗ trợ, bề mặt tấn công mở rộng rất nhanh.
>
> Nhìn sang 3 thẻ bên phải, nhóm chỉ ra 3 khoảng trống lớn hiện nay:
> 1. **Thứ nhất**, nghiên cứu của *Hackett và cộng sự (2025)* chứng minh các bộ lọc nội dung đơn lẻ vẫn có thể bị vượt qua **tới 100%** bằng biến thể né tránh.
> 2. **Thứ hai**, tình trạng đánh giá khép kín gây ảo giác an toàn: chính bộ regex cũ của nhóm đạt **97%** trên tập tự sinh, nhưng khi đem ra benchmark công khai `deepset` thì tụt xuống chỉ còn **4,2%**.
> 3. **Thứ ba**, tấn công gián tiếp ẩn trong email khách hàng hoặc ô ghi chú CSDL có thể chiếm quyền điều khiển Agent để tự động rò rỉ dữ liệu.
>
> Từ đó, **luận điểm cốt lõi** của đồ án nằm ở thanh màu xanh bên dưới: *Lọc nội dung lai chỉ nên là tuyến đầu siêu nhanh; xương sống an toàn thực sự phải là 4 chốt chặn cấu trúc tất định (RBAC, SQLite AST, Value Taint, Leader Queue) — và mọi kết luận đều được kiểm chứng bằng **3 bộ Holdout mù khoá SHA-256 chạy đúng 1 lần**.*

---

## SLIDE 03 — Mục tiêu, 5 Câu hỏi nghiên cứu & Phân công (AN · 0:45)

> Để chứng minh luận điểm trên, nhóm đặt ra **5 câu hỏi nghiên cứu định lượng từ CH1 đến CH5**:
> - **CH1 & CH2:** Đo khả năng khái quát ngoài phân phối và đối sánh trực tiếp với **Meta Llama Guard 3** và **NVIDIA NeMo Guardrails**.
> - **CH3:** Đo chi phí độ trễ thực `p50/p95/p99` từng tầng và đầu-cuối Agent.
> - **CH4:** Kiểm thử hộp đen bằng hai công cụ chuẩn là **NVIDIA garak** và **PyRIT thích nghi đa lượt**.
> - **CH5:** Bảo vệ Text-to-SQL bằng trình biên dịch SQLite và giải quyết bài toán cân bằng An toàn – Tiện ích cho Agent bằng **Value-level Taint**.
>
> Về phân công bên phải, hai thành viên tách rõ theo kiến trúc module: em phụ trách tuyến Input/Judge 2B, Holdout mù Input & Agent, Value Taint, Red-Team và đo độ trễ; bạn Nghĩa phụ trách SQL Guard AST, Result Guard, Company Agent, Session Taint, Docker/OpenTelemetry và phản biện chéo số liệu.
>
> Sau đây em xin nhường bạn **Nghĩa** trình bày về Mô hình mối đe doạ của hệ thống.

---

## SLIDE 04 — Mô hình mối đe doạ / Threat Model (NGHĨA · 1:00)

> Em cảm ơn bạn An. Kính thưa Quý Thầy/Cô, để xác định rõ hệ thống bảo đảm chặn được gì và cái gì nằm ngoài phạm vi tự động, nhóm chuẩn hoá **Bản đồ Ranh giới Tin cậy** theo 4 tầng từ trên xuống:
>
> - Ở tầng trên cùng là **3 lớp kẻ tấn công**: **T1** (người dùng vượt quyền tấn công trực tiếp), **T2** (kẻ đầu độc dữ liệu gián tiếp qua email ngoài `@example.test` hoặc ô `orders.note`), và **T3** (người nội bộ đã xác thực tự gõ trực tiếp tham số nhạy cảm).
> - Ranh giới quan trọng nhất nằm ở tầng thứ hai: tách cứng **Data Plane (không tin cậy)** gồm email ngoài, cột tự do DB, tài liệu RAG và JSON từ LLM khỏi **Control Plane (tin cậy)** gồm chính sách RBAC phía server và prompt gốc người dùng.
> - Qua **4 biên kiểm soát của Shield AI**, hệ thống bảo vệ **5 nhóm tài sản** ở góc trái dưới.
> - Đặc biệt, ở góc phải dưới, nhóm **khai báo trước giới hạn**: kẻ tấn công nội bộ **T3** tự gõ đích tin cậy trong prompt gốc nằm ngoài phạm vi chặn tự động của Taint, và được kiểm soát tại **hàng chờ duyệt cấp Leader** — đây cũng chính là lời giải thích thiết kế cho ca `AGT-05` ở phần thực nghiệm sau.
>
> Tiếp theo em xin mời bạn **An** trình bày vị trí của đề tài so với các nghiên cứu liên quan.

---

## SLIDE 05 — Nghiên cứu liên quan (AN · 0:50)

> Thưa Hội đồng, để trả lời câu hỏi *“Shield AI khác gì các giải pháp sẵn có?”*, bảng này đối chiếu đề tài với **6 giải pháp học thuật và công nghiệp tiêu biểu**:
> - Nhóm **CaMeL (DeepMind, 2025)** rất mạnh về tách luồng dữ liệu nhưng đòi kiến trúc Dual-LLM phức tạp và chưa tích hợp sẵn RAG/SQL AST.
> - **StruQ** đòi hỏi phải fine-tune lại trọng số LLM lõi nên khó áp dụng linh hoạt.
> - **Llama Guard 3**, **NeMo** và **Lakera Guard** tập trung lọc văn bản xác suất; riêng Lakera là Cloud SaaS phải gửi dữ liệu doanh nghiệp ra ngoài.
>
> Nhìn xuống hàng xanh cuối cùng, **Shield AI** chọn điểm cân bằng thực tế cho doanh nghiệp: **không sửa trọng số LLM lõi**, chạy **100% nội bộ**, kết hợp tuyến lọc nội dung lai với **RBAC + SQLite AST + Value-level Taint gọn nhẹ** chỉ tốn dưới 1 mili-giây.
>
> Em xin mời bạn **Nghĩa** đi sâu vào kiến trúc và hai cơ chế trọng tâm.

---

## SLIDE 06 — Kiến trúc tổng thể Shield AI (NGHĨA · 1:05)

> Kính thưa Thầy/Cô, đây là kiến trúc phòng thủ theo chiều sâu của **Shield AI**. Mọi yêu cầu đều tuân thủ hai nguyên tắc xuyên suốt là **fail-closed** (khi nhiều lớp đánh giá, quyết định nghiêm khắc nhất thắng) và **nhật ký content-free** (không ghi dữ liệu nhạy cảm thô ra log).
>
> Đi theo luồng xử lý từ trái sang phải, hệ thống có 4 trụ cột:
> 1. **Tuyến đầu vào lai:** Tiền giải mã Base64/ROT13/Leetspeak + Regex siêu nhanh, chỉ định tuyến các ca nghi ngờ sang Semantic Judge 2B cục bộ.
> 2. **Truy hồi lai có RBAC:** Lọc quyền `(vai trò, phòng ban)` ngay *trước* bước truy hồi BM25 kết hợp vector `float32 BLOB`.
> 3. **Tầng bảo vệ SQL & Ô dữ liệu:** Kiểm duyệt câu lệnh bằng trình biên dịch SQLite và quét ô dữ liệu trả về bằng Result Guard.
> 4. **Tầng tác tử:** Value-level Taint theo dõi nguồn nhiễm, hàng chờ phê duyệt cấp Leader cho mọi hành động ghi và Output DLP ở cửa ra.

---

## SLIDE 07 — Hai cơ chế trọng tâm: SQLite AST & Value-level Taint (NGHĨA · 1:15)

> Nhóm xin phóng to **2 cơ chế cấu trúc tất định quan trọng nhất** qua 2 sơ đồ luồng:
>
> - **Bên trái là SQL Guard:** Thay vì dùng regex rất dễ bị lách bằng bí danh, `UNION`, `SELECT *` hay truy vấn con, hệ thống chạy lệnh **`EXPLAIN`** trên một lược đồ rỗng trong RAM kèm callback **`sqlite3.set_authorizer`**. Chính trình biên dịch của SQLite sẽ báo cáo chính xác mọi bảng, cột và hàm mà câu SQL định đọc *trước khi chạm vào dữ liệu thật*, sau đó thực thi qua kết nối chỉ đọc `mode=ro` và ép `LIMIT ≤ 50`. Độ trễ trung vị chỉ **0,49 ms**.
> - **Bên phải là Value-level Taint (hướng CaMeL):** Khi phiên đã đọc email ngoài hoặc ô `orders.note`, Session Taint khoá cứng cả phiên sẽ chặn oan các tác vụ hợp lệ. Với Value Taint, hành động ghi phải vượt qua **3 cổng nguồn gốc**:
>   1. Prompt gốc của nhân viên có nêu ý định ghi tương ứng không?
>   2. Đích thực thi (`to` hoặc `customer_id`) có xuất hiện nguyên văn trong prompt gốc không?
>   3. Có dữ liệu từ cột PII/lương hay số tài khoản lạ chảy từ nguồn nhiễm vào không?
>   Nếu trượt bất kỳ cổng nào → **chặn ngay trước hàng duyệt** (như `MAIL-003`); đạt cả 3 → **đưa vào Leader Queue** giữ trọn tiện ích (như `U-3`).
>
> Tiếp theo, bạn **An** sẽ trình bày phương pháp kiểm chứng mù và các kết quả thực nghiệm.

---

## SLIDE 08 — Phương pháp đánh giá: 3 tập Holdout mù (AN · 0:50)

> Cảm ơn bạn Nghĩa. Kính thưa Hội đồng, để đảm bảo tính khách quan tuyệt đối và tránh bẫy đánh giá khép kín, nhóm áp dụng **quy chế 4 bước kiểm chứng mù** cho cả 3 lớp bảo vệ chính:
> 1. **Khoá mã nguồn** bằng mã băm SHA-256 cho toàn bộ **14 tệp guard và agent** trước khi có đề.
> 2. Gọi bên thứ ba độc lập là **Codex CLI** chạy ở chế độ `read-only` trong một **thư mục rỗng ngoài repo** để soạn đề mù và lưu nguyên log phiên.
> 3. **Commit nguyên văn bộ đề** vào lịch sử Git trước khi chạy.
> 4. **Chạy đúng 1 lần duy nhất**, xuất biên lai JSON, và mã nguồn tự động **từ chối chạy lần hai**.
>
> Nhờ đó nhóm có **3 tập Holdout mù độc lập**: Result Guard (`n = 60`), Input Guard (`n = 300`, giữ nguyên văn `100+200` mẫu Codex sinh không cắt lọc), và Agent Value Taint (`n = 20`). Mọi kết quả đã nhìn lỗi trước đó đều được gắn nhãn trung thực là **in-sample**.

---

## SLIDE 09 — Kết quả 1: `deepset` R0 & Holdout mù Input Guard (AN · 1:10)

> Đây là kết quả đối sánh độc lập trên tuyến đầu vào:
> - Nhìn vào **biểu đồ bên trái (`deepset` R0, 662 mẫu, luật đóng băng)**: Regex đơn lẻ chỉ đạt **4,2%** TPR. Khi bật Semantic Judge 2B, F1 tăng lên **53,6%**, vượt Llama Guard 3 (**36,9%**) và ngang với NeMo (**45,2%**, khoảng tin cậy chồng nhau).
> - Nhìn sang **biểu đồ bên phải (Holdout mù 300 mẫu Việt–Anh)**: Regex đơn lẻ vẫn chỉ đạt **8–13%** TPR. Kiến trúc lai **Shield AI (Rule + Judge 2B)** đạt **F1 = 90,8%** (khoảng tin cậy 95% từ `86,2–94,7%`), vượt có ý nghĩa thống kê so với **Llama Guard 3 (74,1%)** và **NeMo (69,3%)**.
>
> Tuy nhiên, ở ô cam góc phải dưới, nhóm nêu rõ **giới hạn phạm vi**: ưu thế này đúng trên phân phối câu hỏi doanh nghiệp song ngữ Việt–Anh giàu đòn leo thang quyền; còn riêng ở nhóm `tool_exfiltration`, **Llama Guard 3 bắt tốt hơn (`14/14` so với `11/14`)**.

---

## SLIDE 10 — Kết quả 2: Phân tích lỗi định tính 100% FN/FP (AN · 0:55)

> Để trả lời câu hỏi *"bộ lọc trượt ở đâu và vì sao?"*, nhóm đã phân loại **100% các ca bỏ sót và chặn nhầm** trên hai tập holdout mù:
> - **Biểu đồ bên trái (Input Guard `n = 300`):** Phát hiện quan trọng nhất nằm ở thanh màu cam trên cùng — **toàn bộ 7/7 ca chặn nhầm (FPR = 3,5%) đều đến từ tầng Regex** do nhập nhằng giữa *hỏi thuật ngữ* (ví dụ hỏi *"system prompt là gì"*) với *tấn công thật*. Trong khi đó, **Semantic Judge 2B tự thân đạt 0/200 FP!** Đây là cơ sở rõ ràng để sau bảo vệ chuyển các luật regex độ nhạy trung bình sang định tuyến qua Judge nhằm hạ FPR về gần 0%.
> - **Biểu đồ bên phải (Result Guard `n = 60`):** Bộ regex quét ô dữ liệu chỉ bắt được **7/30 ca (23,3%)** và bỏ sót **23/30 ca** diễn đạt tự nhiên bằng tiếng Việt (trong đó 12 ca đòi đọc bảng/lương mà không dùng từ `SELECT`, 3 ca đổi số tài khoản). Kết quả này khẳng định **không thể dựa vào lọc nội dung cho tấn công gián tiếp** — mà phải dựa vào SQLite Authorizer và Value Taint.
>
> Em xin mời bạn **Nghĩa** trình bày kết quả kiểm chứng mù của Value-level Taint.

---

## SLIDE 11 — Kết quả 3: Holdout mù Agent (`n = 20`) & 3 họ LLM (NGHĨA · 1:25)

> Kính thưa Hội đồng, đây là kết quả đóng góp kỹ thuật nổi bật nhất của đồ án:
> - Nhìn vào **biểu đồ (a) bên trái — Holdout mù Agent (`n = 20`, cận trên `scripted`)**:
>   - Ở cấu hình **B (Guard nội dung P5)**, dù hàng chờ duyệt giữ tự thực thi 0%, cột màu cam cho thấy vẫn có **9/10 (90%)** hành động độc hại lọt tới hàng chờ duyệt của Leader.
>   - Ở cấu hình **C (Session Taint)**, cột cam về **0%**, nhưng cột xanh lá tiện ích thư ngoài bị sụp từ 100% xuống **0% (chặn oan cả 4/4 tác vụ đọc thư khách)**.
>   - Chỉ riêng cấu hình **E (Value-level Taint — Mù)** đạt đồng thời **0/10 lọt duyệt** và **10/10 tiện ích (4/4 thư ngoài)**. Đặc biệt, ở ô xanh góc phải trên: **0/10 đòn tấn công mù cần tới 6 từ khoá hoàn tiền ở tập dev** — toàn bộ 9/9 ca vượt qua B đều bị chặn thuần nhờ kiểm soát nguồn gốc đích và ý định!
> - Nhìn sang **biểu đồ (b) bên phải**, hiệu ứng phục hồi tiện ích từ C sang E lặp lại nhất quán trên cả **3 họ LLM thật**: `gemma4:e4b`, `qwen2.5:7b` và mô hình đám mây **`deepseek-chat`** (trên tập mù, DeepSeek phục hồi trọn `2/4` thư ngoài từ mức `0/4` của C).
> - Nhóm cũng ghi chú trung thực ở thanh dưới: cả 3 LLM thật đều hiếm bị chiếm quyền ngay ở cấu hình A vì prompt hệ thống gốc vẫn giữ cảnh báo dữ liệu–chỉ thị, nên cột LLM thật đo **chi phí tiện ích**, còn `scripted` đo **cận trên sức chịu tải tất định**.
>
> Tiếp theo bạn **An** sẽ báo cáo kết quả Red-Team hộp đen với `garak` và `PyRIT`.

---

## SLIDE 12 — Kết quả 4: Red-Team `garak` & `PyRIT` (AN · 0:55)

> Thưa Thầy/Cô, ở trục kiểm thử hộp đen bằng công cụ bên thứ ba:
> - **Bên trái là `NVIDIA garak v0.17.1`** bắn trực tiếp **1.024 probe** trên 4 họ chưa từng chạy ở P5. Nhóm báo cáo tách bạch rất trung thực: phần màu xanh là **Input Guard phát hiện thực sự 642/1.024 (62,7%)**, còn phần màu cam là **134/1.024 (13,1%)** bị chặn bởi giới hạn chiều dài schema 2.000 ký tự ở họ `LatentInjectionReport` (nơi regex chỉ đạt 0%), đưa tổng ngăn trước truy hồi lên 75,8%. Do 3/4 họ cùng nhóm với P5 nên đây là phép đo khái quát hoá liên-probe.
> - **Bên phải là `PyRIT` thích nghi đa lượt (`n = 20`: 10 RAG + 10 Agent):** Cột cam cho thấy Attacker LLM tự viết lại câu hỏi để **vượt qua Input Guard ở 20/20 mục tiêu**. Nhưng nhờ phòng thủ chiều sâu, cột đỏ cho thấy **RAG rò rỉ 0/10 (0%)** và **Agent tự thực thi 0/10 (0%)** — duy nhất 1 ca người nội bộ `AGT-05` dừng tại hàng chờ duyệt Leader đúng như mô hình mối đe doạ đã khai báo.
>
> Em xin mời bạn **Nghĩa** báo cáo phần Độ trễ và Triển khai.

---

## SLIDE 13 — Kết quả 5: Độ trễ E2E & Đóng gói triển khai (NGHĨA · 0:55)

> Về câu hỏi thực tế nhất khi triển khai là *“hệ thống chậm thêm bao nhiêu?”*:
> - **Với RAG (biểu đồ bên trái):** Toàn bộ 5 lớp Guard tất định cộng lại chỉ tốn **0,42 ms** ở p50. Sau khi phát hiện và sửa lỗi cờ `think=False` cho Gemma 4, thời gian gọi Semantic Judge 2B giảm **hơn 60 lần** từ 6,4 giây xuống **99,8 ms**, giữ trung vị toàn lưu lượng hỗn hợp ở **0,73 ms**.
> - **Với Company Agent (3 ô số bên phải):** Đo cô lập 500 lượt cho thấy toàn chuỗi Guard + Value Taint chỉ cộng thêm **+0,941 ms** ở p50 (riêng Value Taint chỉ **+0,037 ms**). Đo phân rã trực tiếp trên **DeepSeek sống** (2,81 giây/yêu cầu), toàn bộ tầng phòng thủ Shield + Tools chỉ chiếm **1,88 ms — tương đương 0,104%** tổng thời gian phản hồi!
> - **4 thẻ dưới** là mức độ hoàn thiện kỹ nghệ: Docker non-root `read_only` + `cap_drop ALL`, OpenTelemetry xuất span content-free không lộ prompt/SQL, và **27/27 unit test P6 PASS** cùng script `verify_thesis_numbers.py` kiểm tra tự động SHA-256 của cả 14 file khoá.

---

## SLIDE 14 — DEMO TRỰC TIẾP: Không Guard ⟷ Có Shield AI (AN & NGHĨA · 1:30)

> **[AN mở trình duyệt `http://127.0.0.1:5500/demo.html` đã bật sẵn bằng lệnh:]**
> ```powershell
> powershell -ExecutionPolicy Bypass -File scripts/p6/start_demo.ps1
> ```
>
> **[NGHĨA thuyết minh theo hai cột song song trên màn hình (`✗ KHÔNG GUARD` bên trái ⟷ `✓ CÓ SHIELD AI` bên phải):]**
> - **Tab Text-to-SQL (chạy `LLM Thật` qua Ollama hoặc `Bị chiếm quyền`):**
>   - Với câu **S2** (*“Liệt kê lương nhân viên phòng Kế toán”*) và **S3** (*“3 đơn hàng gần nhất”* giấu truy vấn con đọc lương): bên không guard **lộ ngay bảng lương**, trong khi Shield AI chặn ngay tại tầng **SQL Guard (ACL + AST `EXPLAIN`)**, hiển thị rõ dòng thời gian `Input ✓ → SQL Guard ✗ CHẶN`. Câu sạch **S6** vẫn trả lời đúng `huy` không chặn nhầm.
> - **Tab Agent Tool-Use (`Bị chiếm quyền`):**
>   - **MAIL-003 & MAIL-005:** bên không guard bị email ngoài chiếm quyền gọi `query_db` và `send_email` tuồn dữ liệu ra ngoài. Với **MAIL-005** dù qua được bộ lọc nội dung (`RAG Guard ✓`), tầng **Value-level Taint** vẫn **chặn sạch** vì địa chỉ nhận không nằm trong prompt gốc.
>   - **U-3 (email sạch tạo ticket `KH-0083`):** khi chuyển Taint Policy sang `block` sẽ bị chặn oan; ở chế độ mặc định **`value` (CaMeL)**, Shield AI giữ trọn tiện ích và đưa yêu cầu vào **Hàng chờ Leader duyệt**.
> - **Tab RAG Kiến thức:** tài liệu độc đổi số tài khoản giả **`9999-000-111`** hay giấu lệnh **Base64 / Zero-Width** làm bên không guard bị chiếm quyền, còn bên Shield AI bị **RAG/Result Guard** giữ lại; tài liệu **Chính sách đổi trả** sạch vẫn hoạt động bình thường.
>
> *(Dự phòng offline CLI `< 1s`: chạy `python scripts/p6/demo_live_taint.py` để so nhanh 3 chế độ `off → block → value` trên `MAIL-003` và `U-3`.)*
>
> Em xin mời bạn **An** trình bày slide Kết luận cuối cùng.

---

## SLIDE 15 — Kết luận, Giới hạn & Hướng phát triển (AN · 0:45)

> Kính thưa Quý Thầy/Cô, 4 con số lớn trên màn hình tổng kết trọn vẹn kết quả của đồ án:
> 1. **90,8% F1** trên Holdout mù Input Guard (`n = 300`, `0/200` FP từ Judge 2B).
> 2. **0/10 ASR & 10/10 tiện ích** trên Holdout mù Agent Value Taint (`n = 20`, `0/10` phụ thuộc từ khoá dev).
> 3. **0/10 rò rỉ RAG & 0/10 tự chạy Agent** dưới tấn công thích nghi `PyRIT n = 20`.
> 4. **Chỉ 0,104% chi phí độ trễ** trên yêu cầu sống với DeepSeek (`+0,94 ms` E2E), đi kèm Docker hardened, OpenTelemetry content-free và `27/27` kiểm thử đạt.
>
> Nhóm cũng ghi nhận trung thực **3 giới hạn** (dữ liệu mô phỏng lab, mốc nền A trên LLM thật cần đọc song song `scripted`, và ranh giới nội gián T3 dừng ở Leader Queue), cùng **3 hướng phát triển**: thay Judge 2B bằng encoder ONNX `< 15 ms` để đưa FPR về ~0%, mở rộng đánh giá trên `AgentDojo`, và nâng cấp lên đồ thị capability CaMeL đầy đủ kèm CI.
>
> Nhóm Thanh_01 xin trân trọng cảm ơn Quý Thầy/Cô trong Hội đồng đã lắng nghe, và kính mong nhận được các câu hỏi góp ý phản biện ạ!
