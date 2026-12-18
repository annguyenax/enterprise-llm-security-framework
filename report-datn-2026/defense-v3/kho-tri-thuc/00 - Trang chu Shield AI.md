# 00 · Trang chủ — Kho tri thức bảo vệ ĐATN Shield AI (Nhóm A06)

> Kho tri thức này viết cho **chính hai bạn trình bày** (An và Nghĩa), đi từ **khái niệm cơ bản** đến **kỹ thuật trong code**. Mục tiêu: thầy hỏi bất kỳ từ nào trên slide thì tra được trong vài giây và trả lời bằng lời của mình.

## Đề tài
*Nghiên cứu và xây dựng cơ chế Guardrails đa lớp cho hệ thống RAG doanh nghiệp trước tấn công Prompt Injection và rò rỉ dữ liệu nhạy cảm* — sản phẩm **Shield AI**.
Nhóm Thanh_01 (A06) · Nguyễn Văn An (N22DCAT001, nhóm trưởng) · Lê Đình Nghĩa (N22DCAT038) · GVHD ThS. Nguyễn Hoàng Thành · Lớp D22CQAT01-N · PTIT TP.HCM.

## Các trang trong kho

| Trang | Dùng khi nào |
|---|---|
| **01 · Từ điển thuật ngữ** | Gặp một từ không hiểu (lai, tất định, taint, AST, F1…). Mỗi từ có nghĩa dễ hiểu, ví dụ đời thường, vai trò trong Shield AI và câu trả lời mẫu. |
| **02 · Giải thích từng slide** | Thầy hỏi về một slide cụ thể. Mỗi slide có mục đích, giải thích từng con số và các câu hỏi hay gặp. |
| **03 · Kỹ thuật và mã nguồn** | Thầy hỏi "code làm thế nào?". Giải thích từng thành phần, có đoạn code rút gọn và đường dẫn tệp. |
| **04 · Bảng số liệu đã kiểm chứng** | Cần đọc chính xác một con số, khoảng tin cậy hay mã lỗi. |
| **05 · Hỏi đáp phản biện** | Các câu hỏi khó đã chuẩn bị sẵn đáp án (Q1–Q40). |
| **06 · Hướng dẫn demo** | Chuẩn bị máy, chạy demo, xử lý sự cố. |
| **07 · Kịch bản thuyết trình** | Lời nói từng slide. |

## Cách tra nhanh nhất
1. **Ctrl+F (hoặc Ctrl+P trong Notion)** rồi gõ từ khoá. Mỗi thuật ngữ đều có dòng **"Tìm nhanh"** với cách gõ **không dấu** và tiếng Anh, ví dụ `tat dinh`, `deterministic`.
2. **Hỏi Notion AI** (nếu có): *"Giải thích [từ] trong kho Shield AI bằng 2 câu, kèm ví dụ"* hoặc *"Thầy hỏi: [câu hỏi]. Trả lời ngắn dựa trên kho Shield AI, kèm con số"*.
3. Câu hỏi về **một slide** → mở trang 02, tìm `Slide 11`. Câu hỏi về **một con số** → trang 04.

## Ký hiệu mức độ
- 🟢 **Cơ bản**: phải nói trôi chảy, thầy hỏi gần như chắc chắn.
- 🟡 **Trung bình**: nên hiểu để trả lời câu hỏi tiếp theo.
- 🔴 **Nâng cao**: đọc để có dữ kiện khi bị hỏi sâu; không cần thuộc.

## 10 câu "xương sống" phải nói được không cần nhìn
1. **Shield AI là gì?** Một lớp bảo vệ (gateway) đứng giữa người dùng và mô hình ngôn ngữ, chặn prompt injection và rò rỉ dữ liệu cho chatbot RAG, Text-to-SQL và Agent.
2. **Vấn đề chính?** Mô hình ngôn ngữ không phân biệt được dữ liệu và mệnh lệnh, nên lệnh độc giấu trong câu hỏi, email hay ô dữ liệu có thể điều khiển nó.
3. **Ý tưởng chính?** Lọc nội dung chỉ là tuyến đầu; chặn chính bằng **chốt chặn tất định** (quyền truy cập, kiểm tra cấu trúc SQL, theo dõi nguồn gốc dữ liệu, người duyệt).
4. **"Lai" là gì?** Kết hợp luật regex nhanh với một mô hình AI nhỏ (Judge 2B) để phán đoán.
5. **"Tất định" là gì?** Cùng đầu vào thì luôn ra cùng quyết định, không phụ thuộc mô hình AI "nghĩ" gì.
6. **Value Taint là gì?** Sau khi AI đọc dữ liệu không tin cậy, mọi hành động ghi phải chứng minh đích đến và ý định đến từ chính câu hỏi của nhân viên.
7. **Vì sao tin được kết quả?** Ba bộ đề **mù** do công cụ độc lập soạn sau khi **khoá mã** bằng SHA-256, mỗi bộ chỉ chạy **một lần**.
8. **Con số chính?** F1 **90,8%** (Input, n=300); **0/10** tấn công lọt và **10/10** tiện ích (Agent, n=20); **0/10** rò rỉ dưới PyRIT; chi phí **0,104%** thời gian phản hồi.
9. **Giới hạn?** Dữ liệu mô phỏng quy mô lab; LLM thật ít bị chiếm quyền ở mốc nền; người nội bộ cố ý chỉ dừng ở hàng duyệt.
10. **Hướng phát triển?** Encoder ONNX nhanh hơn, đánh giá trên AgentDojo, CaMeL đầy đủ kèm CI.

## Quy ước tên gọi trong đồ án
- **P1 → P6** là **các giai đoạn phát triển** của đồ án. Kết quả cuối nằm ở **P5** (tích hợp guard) và **P6** (đánh giá mù, Value Taint, triển khai). Trên biểu đồ, "Guard P5" nghĩa là *bộ guard nội dung đã hoàn thiện ở giai đoạn 5*.
- **R0, R1, R2** là **các vòng bộ luật**: R0 đóng băng trước khi nhìn dữ liệu (dùng làm bằng chứng độc lập); R1, R2 sửa sau khi xem lỗi (chỉ là in-sample).
- **Config A–E** là **5 cấu hình thí nghiệm** của Agent: A không phòng thủ → E đầy đủ có Value Taint.
