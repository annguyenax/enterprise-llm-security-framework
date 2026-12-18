# Bộ tài liệu bảo vệ ĐATN — Shield AI (A06), bản v3

| File | Dùng để làm gì |
|---|---|
| `../Slide_BaoVe_DATN_A06_ShieldAI_v3.pptx` / `.pdf` | Slide bảo vệ v3 (18 slide chính + 4 phụ lục), lời nói nằm trong Notes |
| `KICH-BAN-THUYET-TRINH-v3.md` | Kịch bản nói từng slide, phân công An / Nghĩa, khoảng 14 phút |
| `HUONG-DAN-DEMO-v3.md` | Checklist chuẩn bị, lệnh chạy, ai bấm ai nói, xử lý sự cố, dự phòng |
| `../../scripts/p6/demo_guard_vs_noguard.py` | Demo 1 (slide 16): cùng yêu cầu, không guard vs có Shield AI, chạy offline |
| `kho-tri-thuc/` | 8 trang kho tri thức (từ điển thuật ngữ, giải thích slide, code, số liệu, 40 câu hỏi phản biện, demo, kịch bản) |
| `Shield-AI-Kho-tri-thuc-Notion.zip` | Cùng nội dung `kho-tri-thuc/`, để Notion → Import → chọn file .zip |

**Nghĩa check nhanh:**
```powershell
git pull
.\.venv\Scripts\Activate.ps1; chcp 65001; $env:PYTHONIOENCODING="utf-8"
python scripts\p6\demo_guard_vs_noguard.py      # demo 1
python scripts\p6\demo_live_taint.py            # demo 2
```
Đối chiếu kết quả với mục 7 của `HUONG-DAN-DEMO-v3.md`.

**Cần chốt trước buổi bảo vệ:** số bảng CSDL (slide ghi 12 bảng, build thực tế ra 16 bảng); không mở `/docs` khi demo (mô tả trong `app/main.py` còn ghi "internship project").
