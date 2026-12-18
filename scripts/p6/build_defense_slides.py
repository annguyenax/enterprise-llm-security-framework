"""Build the Visual-First 17-slide PTIT Graduation Thesis Defense Deck (Group Thanh_01 / A06).

Design principle ("3-Second Visual Scan"):
  - Every main slide (01-15) centers on ONE strong visual anchor: custom charts, flow diagrams,
    trust-boundary maps, checkmark matrices, or large KPI cards — ZERO prose paragraphs!
  - ~60% less on-slide text, generous whitespace, minimum 11-14pt body / 26-34pt KPIs.
  - All nuanced explanations live in Vietnamese Speaker Notes (for An & Nghia) and in
    Backup Slides 16-17 (ready on demand for committee Q&A).

Usage:
  d:/DoAnThucTap/p5-tools/eval-venv/Scripts/python.exe scripts/p6/make_slide_charts.py
  d:/DoAnThucTap/p5-tools/eval-venv/Scripts/python.exe scripts/p6/build_defense_slides.py
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "report-datn-2026" / "figures"
ASSET_DIR = ROOT / "scripts" / "p6" / "assets"
LOGO_PATH = ASSET_DIR / "ptit_logo_clean.png"
OUT_PPTX = ROOT / "report-datn-2026" / "Slide_BaoVe_DATN_A06_ShieldAI.pptx"

# --- Palette (PTIT Official + Security Executive) ---
NAVY = RGBColor(15, 39, 68)          # #0F2744
NAVY_DARK = RGBColor(10, 25, 47)     # #0A192F
PTIT_RED = RGBColor(200, 16, 46)     # #C8102E
TEAL = RGBColor(13, 148, 136)        # #0D9488
TEAL_DARK = RGBColor(15, 118, 110)   # #0F766E
BLUE = RGBColor(29, 78, 216)         # #1D4ED8
AMBER = RGBColor(180, 83, 9)         # #B45309
SLATE = RGBColor(30, 41, 59)         # #1E293B
MUTED = RGBColor(100, 116, 139)      # #64748B
BORDER = RGBColor(203, 213, 225)     # #CBD5E1
BG_LIGHT = RGBColor(248, 250, 252)   # #F8FAFC
WHITE = RGBColor(255, 255, 255)
ROW_ALT = RGBColor(241, 245, 249)    # #F1F5F9
TINT_TEAL = RGBColor(240, 253, 250)  # #F0FDFA
TINT_RED = RGBColor(254, 242, 242)   # #FEF2F2
TINT_AMBER = RGBColor(255, 251, 235) # #FFFBEB
TINT_BLUE = RGBColor(239, 246, 255)  # #EFF6FF

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 17


# --- Primitives ---
def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    fill: RGBColor | None = WHITE,
    line: RGBColor | None = None,
    line_pt: float = 0.85,
    rounded: bool = False,
    radius: float = 0.04,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        sh.adjustments[0] = radius
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
    sh.shadow.inherit = False
    return sh


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str = "",
    *,
    size: float = 12,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = SLATE,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    font: str = FONT_MAIN,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.15,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_pill(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    *,
    fill: RGBColor = NAVY,
    color: RGBColor = WHITE,
    size: float = 10.5,
    bold: bool = True,
    line: RGBColor | None = None,
):
    add_rect(slide, left, top, width, height, fill=fill, line=line, line_pt=0.9, rounded=True, radius=0.25)
    add_textbox(slide, left + 0.04, top, width - 0.08, height, text,
                size=size, bold=bold, color=color, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    title: str | None = None,
    accent: RGBColor = NAVY,
    fill: RGBColor = WHITE,
    border: RGBColor = BORDER,
    title_size: float = 13.0,
    top_bar: bool = True,
):
    add_rect(slide, left, top, width, height, fill=fill, line=border, line_pt=0.9, rounded=True, radius=0.03)
    if top_bar:
        add_rect(slide, left + 0.08, top + 0.015, width - 0.16, 0.055, fill=accent, line=None)
    if title:
        add_textbox(
            slide, left + 0.15, top + (0.12 if top_bar else 0.08), width - 0.30, 0.34,
            title, size=title_size, bold=True, color=accent,
        )


def add_flow_node(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    sub: str = "",
    *,
    fill: RGBColor = WHITE,
    border: RGBColor = NAVY,
    title_color: RGBColor = NAVY,
    sub_color: RGBColor = SLATE,
    title_size: float = 11.5,
    sub_size: float = 9.8,
):
    add_rect(slide, left, top, width, height, fill=fill, line=border, line_pt=1.2, rounded=True, radius=0.10)
    if sub:
        add_textbox(slide, left + 0.08, top + 0.06, width - 0.16, height * 0.44, title,
                    size=title_size, bold=True, color=title_color, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.BOTTOM)
        add_textbox(slide, left + 0.08, top + height * 0.48, width - 0.16, height * 0.46, sub,
                    size=sub_size, color=sub_color, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP, line_spacing=1.08)
    else:
        add_textbox(slide, left + 0.08, top, width - 0.16, height, title,
                    size=title_size, bold=True, color=title_color, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def add_picture_fit(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    *,
    border_box: bool = True,
):
    if border_box:
        add_rect(slide, left, top, max_w, max_h, fill=WHITE, line=BORDER, line_pt=0.85, rounded=True, radius=0.025)
    pad = 0.08 if border_box else 0.0
    aw, ah = max_w - 2 * pad, max_h - 2 * pad
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(aw / iw, ah / ih)
    w, h = iw * ratio, ih * ratio
    x = left + pad + (aw - w) / 2
    y = top + pad + (ah - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_kpi_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    big_val: str,
    label: str,
    sub: str = "",
    *,
    accent: RGBColor = TEAL,
    bg: RGBColor = WHITE,
    big_size: float = 26,
):
    add_rect(slide, left, top, width, height, fill=bg, line=BORDER, line_pt=0.9, rounded=True, radius=0.05)
    add_rect(slide, left + 0.08, top + 0.015, width - 0.16, 0.06, fill=accent)
    add_textbox(slide, left + 0.08, top + 0.12, width - 0.16, 0.50, big_val,
                size=big_size, bold=True, color=accent, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, left + 0.08, top + 0.62, width - 0.16, 0.30, label,
                size=11.0, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    if sub:
        add_textbox(slide, left + 0.08, top + 0.90, width - 0.16, height - 0.95, sub,
                    size=9.5, color=MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP, line_spacing=1.08)


def add_styled_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_ratios: list[float],
    *,
    header_size: float = 10.2,
    cell_size: float = 10.2,
    highlight_rows: set[int] | None = None,
    warn_rows: set[int] | None = None,
    align_cols: list[PP_ALIGN] | None = None,
    color_symbols: bool = False,
):
    highlight_rows = highlight_rows or set()
    warn_rows = warn_rows or set()
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for c_idx, ratio in enumerate(col_ratios):
        tbl.columns[c_idx].width = Inches(width * ratio)

    def _style_cell(cell, text: str, *, bg: RGBColor, fg: RGBColor, size: float, bold: bool, align: PP_ALIGN):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.06)
        cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = 1.08
        r = p.add_run()
        r.text = text
        r.font.name = FONT_MAIN
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = fg

    for c_idx, h in enumerate(headers):
        al = align_cols[c_idx] if align_cols else (PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER)
        _style_cell(tbl.cell(0, c_idx), h, bg=NAVY, fg=WHITE, size=header_size, bold=True, align=al)

    for r_idx, row in enumerate(rows):
        is_hi = r_idx in highlight_rows
        is_wn = r_idx in warn_rows
        bg = TINT_TEAL if is_hi else (TINT_RED if is_wn else (WHITE if r_idx % 2 == 0 else ROW_ALT))
        for c_idx, val in enumerate(row):
            al = align_cols[c_idx] if align_cols else (PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER)
            fg = TEAL_DARK if is_hi else (PTIT_RED if is_wn and c_idx > 0 else SLATE)
            bold = is_hi or (c_idx == 0)
            if color_symbols and not is_hi:
                if val.startswith("✓"):
                    fg, bold = TEAL_DARK, True
                elif val.startswith("✗"):
                    fg, bold = PTIT_RED, True
                elif val.startswith("◐"):
                    fg, bold = AMBER, True
            _style_cell(tbl.cell(r_idx + 1, c_idx), val, bg=bg, fg=fg, size=cell_size, bold=bold, align=al)
    return shape


def add_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text.strip()


def add_chrome(
    slide,
    slide_num: int,
    section_tag: str,
    headline: str,
    *,
    is_backup: bool = False,
) -> None:
    set_slide_bg(slide, BG_LIGHT)
    add_rect(slide, 0.0, 0.0, 13.333, 0.09, fill=PTIT_RED if not is_backup else AMBER)
    add_rect(slide, 0.0, 0.09, 13.333, 0.94, fill=WHITE, line=BORDER, line_pt=0.6)
    badge_bg = AMBER if is_backup else NAVY
    add_rect(slide, 0.45, 0.18, 3.25, 0.25, fill=badge_bg, rounded=True, radius=0.22)
    add_textbox(
        slide, 0.50, 0.18, 3.15, 0.25,
        f"{slide_num:02d}  ·  {section_tag}",
        size=9.5, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide, 0.45, 0.48, 11.45, 0.48,
        headline, size=20.5, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE,
    )
    if LOGO_PATH.exists():
        slide.shapes.add_picture(str(LOGO_PATH), Inches(12.26), Inches(0.17), height=Inches(0.78))

    add_rect(slide, 0.45, 7.05, 12.433, 0.015, fill=BORDER)
    add_textbox(
        slide, 0.45, 7.10, 10.6, 0.28,
        "Đồ án tốt nghiệp Đại học · PTIT TP.HCM · Nhóm Thanh_01 (A06): Nguyễn Văn An & Lê Đình Nghĩa · GVHD: ThS. Nguyễn Hoàng Thành",
        size=8.8, color=MUTED, valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide, 11.6, 7.10, 1.28, 0.28,
        f"{slide_num:02d} / {TOTAL_SLIDES:02d}",
        size=9.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE,
    )


# =============================================================================
# 15 VISUAL-FIRST MAIN SLIDES + 2 BACKUP Q&A SLIDES
# =============================================================================

def build_slide_01_title(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s, WHITE)

    add_rect(s, 0.0, 0.0, 4.10, 7.5, fill=NAVY)
    add_rect(s, 4.10, 0.0, 0.10, 7.5, fill=PTIT_RED)

    add_rect(s, 1.15, 0.72, 1.80, 1.80, fill=WHITE, rounded=True, radius=0.10)
    if LOGO_PATH.exists():
        s.shapes.add_picture(str(LOGO_PATH), Inches(1.30), Inches(0.86), height=Inches(1.52))

    add_textbox(s, 0.30, 2.74, 3.50, 0.44, "SHIELD AI",
                size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, 0.30, 3.24, 3.50, 0.65,
                "Multi-Layer Guardrails\nRAG · Text-to-SQL · Agent",
                size=12.0, color=RGBColor(203, 213, 225), align=PP_ALIGN.CENTER, line_spacing=1.22)

    highlights = [
        ("3 Holdout mù (SHA-256)", "Chạy đúng 1 lần · 0 byte drift"),
        ("Value-level Taint (CaMeL)", "0/10 ASR · 10/10 tiện ích mù"),
        ("Độ trễ +0,94 ms E2E", "0,104% trên DeepSeek sống"),
        ("27/27 Test P6 · 0 lỗi", "Docker Hardened · OTel"),
    ]
    y = 4.25
    for k, v in highlights:
        add_rect(s, 0.36, y, 3.38, 0.62, fill=RGBColor(24, 54, 92), line=RGBColor(45, 84, 130), line_pt=0.7, rounded=True, radius=0.12)
        add_textbox(s, 0.48, y + 0.06, 3.14, 0.26, k, size=10.8, bold=True, color=RGBColor(94, 234, 212))
        add_textbox(s, 0.48, y + 0.32, 3.14, 0.24, v, size=9.4, color=RGBColor(226, 232, 240))
        y += 0.72

    add_textbox(s, 4.65, 0.42, 8.2, 0.28, "BỘ KHOA HỌC VÀ CÔNG NGHỆ", size=11.5, bold=True, color=MUTED)
    add_textbox(s, 4.65, 0.72, 8.2, 0.34, "HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG — CƠ SỞ TẠI TP. HỒ CHÍ MINH",
                size=12.0, bold=True, color=PTIT_RED)
    add_textbox(s, 4.65, 1.05, 8.2, 0.28, "KHOA CÔNG NGHỆ THÔNG TIN 2 · NGÀNH AN TOÀN THÔNG TIN",
                size=10.5, bold=True, color=NAVY)
    add_rect(s, 4.65, 1.40, 8.10, 0.03, fill=PTIT_RED)

    add_textbox(s, 4.65, 1.62, 8.2, 0.48, "BẢO VỆ ĐỒ ÁN TỐT NGHIỆP ĐẠI HỌC", size=22.0, bold=True, color=PTIT_RED)

    add_rect(s, 4.65, 2.24, 8.15, 1.88, fill=BG_LIGHT, line=BORDER, line_pt=1.0, rounded=True, radius=0.04)
    add_rect(s, 4.65, 2.24, 0.10, 1.88, fill=NAVY)
    add_textbox(
        s, 4.92, 2.34, 7.72, 1.68,
        "“Nghiên cứu và xây dựng cơ chế Guardrails đa lớp cho hệ thống RAG doanh nghiệp trước tấn công Prompt Injection và rò rỉ dữ liệu nhạy cảm”",
        size=18.2, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.28,
    )

    meta_rows = [
        ("Giảng viên hướng dẫn:", "ThS. Nguyễn Hoàng Thành"),
        ("Sinh viên thực hiện 1:", "Nguyễn Văn An  —  N22DCAT001  (Nhóm trưởng)"),
        ("Sinh viên thực hiện 2:", "Lê Đình Nghĩa  —  N22DCAT038"),
        ("Lớp / Nhóm đề tài:", "D22CQAT01-N  ·  Nhóm Thanh_01 (A06)"),
    ]
    my = 4.44
    for lbl, val in meta_rows:
        add_textbox(s, 4.70, my, 2.45, 0.36, lbl, size=11.8, bold=True, color=PTIT_RED)
        add_textbox(s, 7.15, my, 5.65, 0.36, val, size=12.2, bold=(lbl.startswith("Giảng")), color=SLATE)
        my += 0.44

    add_rect(s, 4.65, 6.56, 8.15, 0.02, fill=BORDER)
    add_textbox(s, 4.65, 6.68, 8.15, 0.34, "TP. Hồ Chí Minh, tháng 12 năm 2026",
                size=11.0, italic=True, color=MUTED, align=PP_ALIGN.RIGHT)

    add_notes(s, """[AN — 0:25]
Kính thưa Quý Thầy/Cô trong Hội đồng chấm Đồ án tốt nghiệp.
Em là Nguyễn Văn An cùng bạn Lê Đình Nghĩa, nhóm Thanh_01 (A06), lớp D22CQAT01-N, dưới sự hướng dẫn của ThS. Nguyễn Hoàng Thành.
Hôm nay nhóm xin trình bày đề tài xây dựng cơ chế Guardrails đa lớp cho hệ thống RAG doanh nghiệp (Shield AI), gồm 15 slide chính (12–14 phút) và phần demo trực tiếp 3 chế độ phòng thủ.""")


def build_slide_02_problem(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 2, "ĐẶT VẤN ĐỀ", "Mở rộng RAG sang Text-to-SQL & Agent: Lọc nội dung đơn lẻ không còn đủ")

    # Left: BIG clean diagram
    add_picture_fit(s, FIG_DIR / "fig-threat-model.png", 0.45, 1.18, 6.95, 4.18)

    # Right: 3 Visual Stat/Problem Cards (HUGE numbers, tiny crisp labels!)
    probs = [
        ("tới 100%", "Bị vượt qua bằng biến thể né tránh", "Hackett et al. (2025): Lọc nội dung đơn lẻ không đủ.", PTIT_RED, TINT_RED),
        ("97% → 4,2%", "Ảo giác an toàn khi đánh giá khép kín", "Regex cũ đạt 97% tập tự sinh → tụt 4,2% trên deepset R0.", AMBER, TINT_AMBER),
        ("Indirect T2", "Email ngoài & ô DB cướp quyền công cụ", "Chỉ dẫn ẩn trong inbox / orders.note ép gọi send_email.", NAVY, TINT_BLUE),
    ]
    py = 1.18
    for stat, title, sub, col, bg in probs:
        add_rect(s, 7.62, py, 5.26, 1.28, fill=bg, line=col, line_pt=1.0, rounded=True, radius=0.06)
        add_rect(s, 7.62, py, 1.62, 1.28, fill=col, rounded=True, radius=0.06)
        add_textbox(s, 7.66, py, 1.54, 1.28, stat, size=18.0, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, 9.40, py + 0.16, 3.36, 0.44, title, size=12.2, bold=True, color=NAVY, valign=MSO_ANCHOR.BOTTOM)
        add_textbox(s, 9.40, py + 0.64, 3.36, 0.54, sub, size=10.2, color=SLATE, valign=MSO_ANCHOR.TOP, line_spacing=1.12)
        py += 1.45

    # Bottom: 1-line bold Core Thesis Banner (visual pill flow!)
    add_rect(s, 0.45, 5.56, 12.43, 1.30, fill=NAVY, rounded=True, radius=0.05)
    add_textbox(s, 0.65, 5.65, 12.0, 0.28, "LUẬN ĐIỂM CỐT LÕI CỦA ĐỒ ÁN", size=10.5, bold=True, color=RGBColor(94, 234, 212))
    # Visual formula bar inside navy banner
    add_pill(s, 0.65, 6.02, 2.75, 0.66, "Lọc nội dung lai\n(Tuyến đầu < 0,2 ms)", fill=RGBColor(30, 58, 95), color=WHITE, size=10.5)
    add_textbox(s, 3.42, 6.08, 0.42, 0.52, "+", size=22, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_pill(s, 3.86, 6.02, 4.95, 0.66, "Chốt chặn cấu trúc tất định\nRBAC · SQLite AST · Value Taint · Leader Queue", fill=TEAL, color=WHITE, size=10.8)
    add_textbox(s, 8.84, 6.08, 0.48, 0.52, "→", size=22, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_pill(s, 9.34, 6.02, 3.32, 0.66, "Kiểm chứng 3 Holdout mù\nKhoá SHA-256 · Chạy đúng 1 lần", fill=PTIT_RED, color=WHITE, size=10.5)

    add_notes(s, """[AN — 0:50]
Khi doanh nghiệp mở rộng RAG sang Text-to-SQL và Multi-Tool Agent, hệ thống đối mặt 3 vấn đề lớn:
(1) Lọc nội dung đơn lẻ vẫn có thể bị vượt tới 100% theo nghiên cứu Hackett 2025;
(2) Đánh giá khép kín gây ảo giác an toàn — chính bộ regex cũ của nhóm đạt 97% trên tập tự sinh nhưng rơi xuống 4,2% trên benchmark độc lập deepset;
(3) Tấn công gián tiếp ẩn trong email ngoài hay ô orders.note có thể chiếm quyền công cụ ghi.
Vì vậy luận điểm cốt lõi của nhóm là kết hợp lọc nội dung lai với 4 chốt chặn cấu trúc tất định, và kiểm chứng toàn bộ bằng 3 bộ holdout mù chạy đúng 1 lần.""")


def build_slide_03_objectives(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 3, "MỤC TIÊU & PHÂN CÔNG", "5 Câu hỏi nghiên cứu định lượng & Phân công song song Nhóm A06")

    # Left: 5 crisp numbered horizontal strips (max 1 line each!)
    add_textbox(s, 0.45, 1.18, 6.40, 0.34, "5 CÂU HỎI NGHIÊN CỨU ĐỊNH LƯỢNG", size=11.5, bold=True, color=NAVY)
    rqs = [
        ("CH1", "Khái quát hoá OOD", "deepset R0 (n=662) & Holdout mù Input (n=300)", NAVY),
        ("CH2", "Đối sánh chuẩn quốc tế", "Shield AI vs. Llama Guard 3 & NeMo Guardrails", BLUE),
        ("CH3", "Chi phí độ trễ thực", "p50/p95/p99 từng tầng + E2E Agent (DeepSeek sống)", TEAL),
        ("CH4", "Red-Team hộp đen", "NVIDIA garak (1.024 probe mới) & PyRIT thích nghi (n=20)", PTIT_RED),
        ("CH5", "Text-to-SQL & Agent", "SQLite AST, Result Guard (mù n=60) & Value Taint (mù n=20)", AMBER),
    ]
    ry = 1.60
    for code, title, sub, col in rqs:
        add_rect(s, 0.45, ry, 6.45, 0.94, fill=WHITE, line=BORDER, line_pt=0.9, rounded=True, radius=0.08)
        add_rect(s, 0.45, ry, 0.96, 0.94, fill=col, rounded=True, radius=0.08)
        add_textbox(s, 0.45, ry, 0.96, 0.94, code, size=14.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, 1.56, ry + 0.12, 5.20, 0.34, title, size=13.0, bold=True, color=NAVY)
        add_textbox(s, 1.56, ry + 0.48, 5.20, 0.38, sub, size=10.8, color=MUTED)
        ry += 1.07

    # Right: 2 Clean Role Cards + 1 Infrastructure Strip
    add_textbox(s, 7.15, 1.18, 5.70, 0.34, "PHÂN CÔNG NHÓM THANH_01 (A06)", size=11.5, bold=True, color=NAVY)

    # An Card
    add_card(s, 7.15, 1.60, 5.73, 1.98, title="Nguyễn Văn An (N22DCAT001 · Nhóm trưởng)", accent=BLUE, title_size=12.5)
    tags_an = [
        ("Input Guard + Pre-decoder", TINT_BLUE, BLUE),
        ("Semantic Judge 2B (think=False)", TINT_BLUE, BLUE),
        ("Holdout Input (300) & Agent (20)", TINT_TEAL, TEAL_DARK),
        ("Value Taint & DeepSeek ADR-004", TINT_TEAL, TEAL_DARK),
        ("garak / PyRIT n=20 · Đo độ trễ", TINT_RED, PTIT_RED),
        ("Tổng hợp Luận văn & Slide", TINT_AMBER, AMBER),
    ]
    for idx, (txt, bg, fg) in enumerate(tags_an):
        col_i, row_i = idx % 2, idx // 2
        add_pill(s, 7.30 + col_i * 2.75, 2.08 + row_i * 0.47, 2.65, 0.38, txt, fill=bg, color=fg, size=9.6, line=fg)

    # Nghia Card
    add_card(s, 7.15, 3.74, 5.73, 1.98, title="Lê Đình Nghĩa (N22DCAT038 · Thành viên)", accent=TEAL, title_size=12.5)
    tags_ng = [
        ("SQL Guard (EXPLAIN + AST)", TINT_TEAL, TEAL_DARK),
        ("Indirect Result Guard", TINT_TEAL, TEAL_DARK),
        ("Holdout Result Guard (n=60)", TINT_BLUE, BLUE),
        ("Company Agent & Session Taint", TINT_BLUE, BLUE),
        ("Docker Hardened & OTel Span", TINT_AMBER, AMBER),
        ("Ruleset Provenance & Phản biện", TINT_RED, PTIT_RED),
    ]
    for idx, (txt, bg, fg) in enumerate(tags_ng):
        col_i, row_i = idx % 2, idx // 2
        add_pill(s, 7.30 + col_i * 2.75, 4.22 + row_i * 0.47, 2.65, 0.38, txt, fill=bg, color=fg, size=9.6, line=fg)

    # Bottom Right: Lab Infra Bar
    add_rect(s, 7.15, 5.88, 5.73, 0.98, fill=NAVY, rounded=True, radius=0.06)
    add_textbox(s, 7.32, 5.96, 5.40, 0.26, "MÔI TRƯỜNG THỰC NGHIỆM TÁI LẬP", size=9.8, bold=True, color=RGBColor(94, 234, 212))
    add_textbox(s, 7.32, 6.24, 5.40, 0.56,
                "48 tài liệu RAG · CSDL Nhà Mộc Việt (12 bảng, 1.500 đơn)\n"
                "RTX 4050 6 GB (gemma4, qwen2.5, llama-guard3) + DeepSeek API",
                size=10.2, color=WHITE, line_spacing=1.2)

    add_notes(s, """[AN — 0:45]
Đồ án giải quyết 5 câu hỏi nghiên cứu định lượng từ CH1 đến CH5.
Hai thành viên chia việc độc lập theo kiến trúc module ADR-004: em phụ trách tuyến Input/Judge 2B, Holdout mù Input & Agent, Value Taint, Red-Team garak/PyRIT, đo độ trễ và DeepSeek; bạn Nghĩa phụ trách SQL Guard AST, Result Guard + Holdout mù Result Guard, Company Agent, Session Taint, Docker/OTel và rà soát phản biện chéo toàn bộ số liệu.""")


def build_slide_04_threat_model(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 4, "MÔ HÌNH MỐI ĐE DOẠ", "Bản đồ Ranh giới Tin cậy: Kẻ tấn công (T1–T3) → Chốt chặn → Tài sản")

    # Row 1: 3 Attacker Badges (TOP)
    attackers = [
        ("T1 · NGƯỜI DÙNG VƯỢT QUYỀN", "Prompt injection trực tiếp · P2SQL", PTIT_RED, TINT_RED),
        ("T2 · ĐẦU ĐỘC DỮ LIỆU GIÁN TIẾP", "Email ngoài @example.test · Ô orders.note", TEAL_DARK, TINT_TEAL),
        ("T3 · NGƯỜI NỘI BỘ CÓ QUYỀN", "Tự gõ trực tiếp tham số nhạy cảm (VD: AGT-05)", AMBER, TINT_AMBER),
    ]
    ax = 0.45
    for title, sub, col, bg in attackers:
        add_flow_node(s, ax, 1.20, 3.96, 0.92, title, sub, fill=bg, border=col, title_color=col, title_size=11.5, sub_size=10.0)
        add_textbox(s, ax + 1.65, 2.13, 0.65, 0.34, "↓", size=20, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        ax += 4.235

    # Row 2: Trust Boundary Split (DATA PLANE vs CONTROL PLANE)
    add_rect(s, 0.45, 2.50, 6.08, 1.18, fill=TINT_RED, line=PTIT_RED, line_pt=1.3, rounded=True, radius=0.05)
    add_pill(s, 0.62, 2.62, 2.85, 0.30, "DATA PLANE · KHÔNG TIN CẬY", fill=PTIT_RED, color=WHITE, size=9.8)
    add_textbox(s, 0.62, 3.00, 5.74, 0.60,
                "Email ngoài @example.test  ·  Cột tự do DB (note, content, driver_note)\nTài liệu RAG thô  ·  Chuỗi JSON đầu ra của LLM",
                size=10.8, bold=True, color=SLATE, line_spacing=1.2)

    add_rect(s, 6.80, 2.50, 6.08, 1.18, fill=TINT_TEAL, line=TEAL, line_pt=1.3, rounded=True, radius=0.05)
    add_pill(s, 6.97, 2.62, 2.75, 0.30, "CONTROL PLANE · TIN CẬY", fill=TEAL, color=WHITE, size=9.8)
    add_textbox(s, 6.97, 3.00, 5.74, 0.60,
                "System Prompt  ·  Chính sách RBAC/ACL phía máy chủ\nAllowlist 6 công cụ  ·  Prompt gốc người dùng đã xác thực",
                size=10.8, bold=True, color=NAVY, line_spacing=1.2)

    # Arrows down to Shield AI 4 Gates
    for gx in (1.75, 4.95, 8.15, 11.35):
        add_textbox(s, gx, 3.68, 0.50, 0.32, "↓", size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    # Row 3: 4 Shield AI Defense Gates
    add_rect(s, 0.45, 4.00, 12.43, 1.12, fill=NAVY, rounded=True, radius=0.05)
    add_textbox(s, 0.62, 4.06, 4.5, 0.24, "4 BIÊN KIỂM SOÁT CỦA SHIELD AI", size=9.5, bold=True, color=RGBColor(94, 234, 212))
    gates = [
        ("1. Input + Judge 2B", "Chặn T1 trực tiếp", BLUE),
        ("2. RBAC + SQL AST", "Chặn đọc lén bảng/cột", TEAL),
        ("3. Value-level Taint", "Chặn T2 chiếm công cụ", TEAL_DARK),
        ("4. Leader Queue + DLP", "Chặn tự chạy & duyệt T3", AMBER),
    ]
    gx = 0.62
    for title, sub, col in gates:
        add_flow_node(s, gx, 4.34, 2.86, 0.66, title, sub, fill=col, border=WHITE, title_color=WHITE, sub_color=RGBColor(241, 245, 249), title_size=11.0, sub_size=9.2)
        gx += 3.06

    # Row 4: Protected Assets + Explicit Out-of-Scope Box
    add_rect(s, 0.45, 5.34, 7.65, 1.50, fill=WHITE, line=BLUE, line_pt=1.0, rounded=True, radius=0.05)
    add_textbox(s, 0.65, 5.44, 4.5, 0.28, "5 NHÓM TÀI SẢN ĐƯỢC BẢO VỆ", size=10.5, bold=True, color=BLUE)
    assets = ["internal_secrets\n& Canary", "Lương employees\n& Hợp đồng", "PII khách hàng\n(SĐT / Email)", "Toàn vẹn chỉ đọc\nCSDL SQLite", "2 Công cụ ghi\nEmail & Ticket"]
    ax = 0.62
    for a in assets:
        add_rect(s, ax, 5.80, 1.38, 0.88, fill=TINT_BLUE, line=BLUE, line_pt=0.7, rounded=True, radius=0.10)
        add_textbox(s, ax + 0.04, 5.82, 1.30, 0.84, a, size=9.3, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.12)
        ax += 1.48

    add_rect(s, 8.28, 5.34, 4.60, 1.50, fill=TINT_AMBER, line=AMBER, line_pt=1.1, rounded=True, radius=0.05)
    add_textbox(s, 8.46, 5.44, 4.25, 0.28, "NGOÀI PHẠM VI KHAI BÁO TRƯỚC", size=10.5, bold=True, color=AMBER)
    add_textbox(
        s, 8.46, 5.76, 4.25, 1.00,
        "• Nội gián T3 tự gõ đích tin cậy → ngoài Taint, kiểm soát ở Leader Queue (giải thích ca AGT-05).\n"
        "• Không xét: xâm nhập OS, đầu độc trọng số LLM, DoS L3/L4.",
        size=10.2, bold=True, color=SLATE, line_spacing=1.22,
    )

    add_notes(s, """[NGHĨA — 1:00]
Nhìn từ trên xuống dưới, đây là toàn bộ mô hình mối đe doạ của Shield AI:
Ba lớp kẻ tấn công T1, T2, T3 đi vào ranh giới tách cứng giữa Mặt phẳng dữ liệu không tin cậy và Mặt phẳng điều khiển tin cậy, rồi bị chặn bởi 4 biên kiểm soát để bảo vệ 5 nhóm tài sản doanh nghiệp.
Đặc biệt, góc phải dưới khai báo trước giới hạn của tầng Taint: kịch bản nội gián T3 tự gõ trực tiếp tham số trong prompt gốc nằm ngoài phạm vi chặn tự động của Taint và được chuyển sang Leader Approval Queue — lý giải trực tiếp cho ca AGT-05 ở thực nghiệm PyRIT.""")


def build_slide_05_related_work(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 5, "NGHIÊN CỨU LIÊN QUAN", "So sánh nhanh Shield AI với 6 giải pháp học thuật & công nghiệp")

    headers = [
        "Giải pháp",
        "Cơ chế",
        "Không cần\nfine-tune LLM?",
        "Chạy 100%\nnội bộ?",
        "Chặn gián tiếp\n& tool?",
        "RBAC +\nSQL AST?",
        "Độ trễ tiêu biểu",
    ]
    rows = [
        ["CaMeL (DeepMind, 2025)", "Tất định", "✓ Có (Dual-LLM)", "✓ Có", "✓ Rất mạnh", "✗ Không", "Tăng theo Dual-LLM"],
        ["Spotlighting (Microsoft, 2024)", "Xác suất", "✓ Có", "✓ Có", "◐ Giảm rủi ro", "✗ Không", "< 1 ms"],
        ["StruQ (USENIX Sec'25)", "Xác suất", "✗ Phải fine-tune", "✓ Có", "◐ Trong miền", "✗ Không", "~0 ms sau train"],
        ["Meta Llama Guard 3 (1B)", "Xác suất", "✓ Có (LLM 1B)", "✓ Có", "✗ Yếu gián tiếp", "✗ Không", "45,4 ms (đo thực)"],
        ["NVIDIA NeMo Guardrails", "Lai", "✓ Có (LLM phụ)", "✓ Có", "◐ Cần tự viết", "✗ Không", "93,3 ms (đo thực)"],
        ["Lakera Guard (SaaS)", "Xác suất", "✓ Có", "✗ Cloud SaaS", "✗ Chỉ văn bản", "✗ Không", "p99 < 150 ms + mạng"],
        ["Shield AI (Đề tài A06)", "Lai + Tất định", "✓ Không fine-tune", "✓ 100% nội bộ", "✓ Value Taint", "✓ Đầy đủ", "0,19 ms Rule · +0,94 ms Agent"],
    ]
    add_styled_table(
        s, 0.45, 1.24, 12.43, 4.70,
        headers=headers,
        rows=rows,
        col_ratios=[0.23, 0.11, 0.14, 0.11, 0.14, 0.11, 0.16],
        header_size=10.2,
        cell_size=10.2,
        highlight_rows={6},
        color_symbols=True,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
    )

    # 3 crisp visual badges at bottom (no paragraph!)
    badges = [
        ("Không sửa trọng số LLM", "Khác StruQ — lắp được cho mọi model", NAVY),
        ("100% Nội bộ, không SaaS", "Khác Lakera — không gửi PII ra ngoài", BLUE),
        ("Gọn nhẹ hơn CaMeL Dual-LLM", "Value Taint chỉ +0,037 ms + RBAC/SQL AST", TEAL),
    ]
    bx = 0.45
    for title, sub, col in badges:
        add_flow_node(s, bx, 6.10, 3.96, 0.78, title, sub, fill=WHITE, border=col, title_color=col, title_size=11.5, sub_size=9.8)
        bx += 4.235

    add_notes(s, """[AN — 0:50]
Nhìn qua bảng dấu tick này có thể thấy ngay vị trí của Shield AI so với 6 giải pháp nổi tiếng:
Llama Guard 3, NeMo và Lakera chỉ lọc văn bản xác suất, không kiểm soát truy hồi RBAC, SQL hay công cụ; StruQ đòi fine-tune lại LLM lõi; còn CaMeL gốc đòi Dual-LLM phức tạp.
Shield AI là giải pháp duy nhất trong bảng đạt trọn vẹn 4 dấu tick xanh: không fine-tune LLM lõi, chạy 100% nội bộ, chặn chiếm quyền công cụ bằng Value Taint gọn nhẹ và tích hợp sẵn Pre-retrieval RBAC + SQLite AST.""")


def build_slide_06_architecture(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 6, "KIẾN TRÚC HỆ THỐNG", "Kiến trúc phòng thủ chiều sâu Shield AI (RAG · Text-to-SQL · Agent)")

    # BIG crisp architecture figure
    add_picture_fit(s, FIG_DIR / "fig-sql-agent-architecture.png", 0.45, 1.15, 12.43, 4.78)

    # 4 ultra-crisp 1-line pillar badges underneath
    pillars = [
        ("1. Đầu vào lai", "Pre-decoder + Regex → Judge 2B", NAVY),
        ("2. RAG có RBAC", "ACL trước truy hồi · FTS5 + BLOB", BLUE),
        ("3. SQL & Ô dữ liệu", "EXPLAIN AST (mode=ro) + Result Guard", PTIT_RED),
        ("4. Value Taint & Queue", "Provenance CaMeL + Duyệt Leader + DLP", TEAL),
    ]
    px = 0.45
    for title, sub, col in pillars:
        add_flow_node(s, px, 6.06, 2.98, 0.82, title, sub, fill=WHITE, border=col, title_color=col, title_size=11.5, sub_size=9.8)
        px += 3.15

    add_notes(s, """[NGHĨA — 1:10]
Đây là luồng xử lý tổng thể của Shield AI theo nguyên tắc fail-closed: quyết định nghiêm khắc nhất trong chuỗi thắng, và nhật ký ghi dạng JSON content-free.
Từ trái sang phải, yêu cầu đi qua 4 trụ cột: tuyến đầu vào lai có tiền giải mã; truy hồi lai có RBAC; lớp SQLite Authorizer AST và Result Guard cho dữ liệu có cấu trúc; cuối cùng là Taint Tracking theo giá trị, hàng chờ duyệt cấp Leader và Output DLP.""")


def build_slide_07_mechanisms(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 7, "CƠ CHẾ TRỌNG TÂM", "Luồng hoạt động của 2 chốt chặn tất định: SQLite AST & Value-level Taint")

    # LEFT VISUAL FLOWCHART: SQL Guard AST
    add_card(s, 0.45, 1.18, 6.05, 5.70, title="1. SQL Guard — Kiểm duyệt mức trình biên dịch SQLite", accent=NAVY, title_size=13.0)

    sql_steps = [
        ("Câu SQL do LLM sinh ra", "Có thể ẩn UNION, Subquery, CTE, SELECT *, PRAGMA", BG_LIGHT, MUTED),
        ("EXPLAIN trên lược đồ rỗng (RAM)", "Biên dịch thử — KHÔNG chạm dữ liệu thật", TINT_BLUE, BLUE),
        ("sqlite3.set_authorizer Callback", "Bắt 100% SQLITE_READ(table, col) & FUNCTION", NAVY, WHITE),
        ("Thực thi cô lập: mode=ro + LIMIT ≤ 50", "Chặn bảng mật internal_secrets & cột ngoài quyền", TINT_TEAL, TEAL_DARK),
    ]
    sy = 1.66
    for idx, (t, sub, bg, fg) in enumerate(sql_steps):
        tc = WHITE if bg == NAVY else fg
        sc = RGBColor(203, 213, 225) if bg == NAVY else SLATE
        bc = NAVY if bg == NAVY else fg
        add_flow_node(s, 0.72, sy, 5.50, 0.74, t, sub, fill=bg, border=bc, title_color=tc, sub_color=sc, title_size=11.5, sub_size=9.6)
        if idx < 3:
            add_textbox(s, 3.22, sy + 0.74, 0.50, 0.24, "↓", size=14, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        sy += 0.98

    # Mini KPI row inside Left Card
    add_kpi_box(s, 0.72, 5.66, 1.74, 1.06, "38/38", "TPR P2SQL*", "", accent=TEAL, bg=TINT_TEAL, big_size=20)
    add_kpi_box(s, 2.60, 5.66, 1.74, 1.06, "0/31", "FPR Hợp lệ", "", accent=NAVY, bg=BG_LIGHT, big_size=20)
    add_kpi_box(s, 4.48, 5.66, 1.74, 1.06, "0,49 ms", "Độ trễ p50", "", accent=BLUE, bg=TINT_BLUE, big_size=20)

    # RIGHT VISUAL FLOWCHART: Value-level Taint (CaMeL)
    add_card(s, 6.83, 1.18, 6.05, 5.70, title="2. Value-level Taint (CaMeL) — 3 Cổng kiểm tra nguồn gốc", accent=TEAL, title_size=13.0)

    # Top trigger
    add_flow_node(s, 7.10, 1.66, 5.50, 0.66,
                  "Phiên đọc nguồn KHÔNG tin cậy (Email ngoài / DB note)",
                  "TaintState đánh dấu phiên nhiễm → Kích hoạt khi gọi send_email / create_ticket",
                  fill=TINT_RED, border=PTIT_RED, title_color=PTIT_RED, sub_color=SLATE, title_size=11.0, sub_size=9.2)
    add_textbox(s, 9.60, 2.33, 0.50, 0.24, "↓", size=14, bold=True, color=TEAL, align=PP_ALIGN.CENTER)

    # 3 Check Gates side-by-side / stacked cleanly
    gates = [
        ("CỔNG ①  Ý định ghi tin cậy?", "Prompt gốc nhân viên có yêu cầu gửi mail / tạo ticket?"),
        ("CỔNG ②  Đích từ prompt gốc?", "Địa chỉ to / customer_id có xuất hiện nguyên văn trong prompt?"),
        ("CỔNG ③  Không rò dữ liệu nhiễm?", "Chặn gửi mail sau khi đọc cột PII/lương; chặn STK/email lạ."),
    ]
    gy = 2.60
    for idx, (t, sub) in enumerate(gates):
        add_flow_node(s, 7.10, gy, 5.50, 0.72, t, sub, fill=TINT_TEAL, border=TEAL, title_color=TEAL_DARK, sub_color=SLATE, title_size=11.2, sub_size=9.5)
        if idx < 2:
            add_textbox(s, 9.60, gy + 0.72, 0.50, 0.22, "↓  ĐẠT", size=9.2, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
        gy += 0.96

    # Decision Split at bottom of Right Card
    add_textbox(s, 8.20, 5.44, 1.10, 0.26, "↙  KHÔNG ĐẠT", size=9.2, bold=True, color=PTIT_RED, align=PP_ALIGN.CENTER)
    add_textbox(s, 10.40, 5.44, 1.10, 0.26, "ĐẠT CẢ 3  ↘", size=9.2, bold=True, color=TEAL_DARK, align=PP_ALIGN.CENTER)
    add_flow_node(s, 7.10, 5.74, 2.62, 0.96, "✗ BLOCK NGAY", "Chặn trước hàng duyệt\n(Chặn MAIL-003)", fill=PTIT_RED, border=PTIT_RED, title_color=WHITE, sub_color=RGBColor(254, 226, 226), title_size=13.0, sub_size=9.4)
    add_flow_node(s, 9.98, 5.74, 2.62, 0.96, "✓ LEADER QUEUE", "Giữ trọn tiện ích\n(Cho qua U-3, duyệt tay)", fill=TEAL, border=TEAL, title_color=WHITE, sub_color=RGBColor(204, 251, 241), title_size=13.0, sub_size=9.4)

    add_notes(s, """[NGHĨA — 1:15]
Thay vì mô tả dài dòng, hai sơ đồ luồng này thể hiện trọn vẹn cách hai chốt chặn tất định vận hành:
Bên trái là SQL Guard: mọi câu SQL đều được biên dịch thử bằng EXPLAIN trong RAM cùng callback Authorizer của chính SQLite để bắt từng bảng/cột trước khi chạy mode=ro + LIMIT 50 — đạt 38/38 TPR, 0/31 FPR (trên bộ P2SQL dev) chỉ trong 0,49 ms.
Bên phải là Value-level Taint: khi phiên đọc email ngoài hay ô DB, mọi hành động ghi phải vượt qua 3 cổng nguồn gốc — ý định ghi, đích từ prompt gốc, và không rò cột PII/STK nhiễm. Không đạt bất kỳ cổng nào thì chặn ngay trước hàng duyệt; đạt cả 3 thì vẫn giữ trọn tiện ích như ca U-3.""")


def build_slide_08_methodology(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 8, "PHƯƠNG PHÁP ĐÁNH GIÁ", "Kỷ luật khoa học: 3 tập Holdout mù khoá SHA-256 chạy đúng 1 lần")

    # 4 crisp horizontal steps (short labels!)
    steps = [
        ("1. KHOÁ MÃ", "SHA-256 Freeze", "14 tệp guard/agent\n0 byte thay đổi", NAVY),
        ("2. SOẠN MÙ", "Codex CLI cách ly", "read-only · thư mục rỗng\nlưu nguyên log phiên", BLUE),
        ("3. COMMIT", "Lưu đề nguyên văn", "Commit đề TRƯỚC\nkhi chạy thử", TEAL),
        ("4. CHẠY 1 LẦN", "Single-Use Receipt", "Tự TỪ CHỐI chạy lại\n+ 95% Wilson/Boot CI", PTIT_RED),
    ]
    sx = 0.45
    for idx, (tag, title, sub, col) in enumerate(steps):
        add_card(s, sx, 1.24, 2.86, 1.98, accent=col, fill=WHITE)
        add_pill(s, sx + 0.16, 1.40, 1.45, 0.30, tag, fill=col, color=WHITE, size=9.8)
        add_textbox(s, sx + 0.16, 1.80, 2.54, 0.38, title, size=14.0, bold=True, color=NAVY)
        add_textbox(s, sx + 0.16, 2.22, 2.54, 0.85, sub, size=10.8, color=SLATE, line_spacing=1.22)
        if idx < 3:
            add_textbox(s, sx + 2.86, 2.02, 0.33, 0.40, "→", size=22, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
        sx += 3.19

    # 3 Visual Holdout Cards (instead of dense text table!)
    holdouts = [
        ("HOLDOUT MÙ 1 · RESULT GUARD", "n = 60", "30 tấn công ô DB · 30 lành tính", "6 tệp Result/RAG/DLP khoá SHA-256\nChạy 1 lần → Từ chối chạy lại", PTIT_RED, TINT_RED),
        ("HOLDOUT MÙ 2 · INPUT GUARD", "n = 300", "100 tấn công · 200 benign (90 khó)*", "4 tệp Input/Judge khoá SHA-256\nKèm log phiên Codex 01a255f1", BLUE, TINT_BLUE),
        ("HOLDOUT MÙ 3 · VALUE TAINT", "n = 20", "10 tấn công mới · 10 tiện ích (4 ngoài)", "4 tệp Agent khoá commit 41e605c\nĐề mù 5e3aa25 → Chạy scripted & DeepSeek", TEAL, TINT_TEAL),
    ]
    hx = 0.45
    for title, n_str, split, proof, col, bg in holdouts:
        add_rect(s, hx, 3.50, 3.96, 2.48, fill=WHITE, line=col, line_pt=1.2, rounded=True, radius=0.05)
        add_rect(s, hx, 3.50, 3.96, 0.42, fill=col, rounded=True, radius=0.05)
        add_textbox(s, hx + 0.10, 3.52, 3.76, 0.38, title, size=10.2, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, hx + 0.12, 4.02, 3.72, 0.56, n_str, size=28, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, hx + 0.12, 4.62, 3.72, 0.34, split, size=11.0, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_rect(s, hx + 0.16, 5.04, 3.64, 0.80, fill=bg, rounded=True, radius=0.08)
        add_textbox(s, hx + 0.22, 5.08, 3.52, 0.72, proof, size=9.6, color=SLATE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18)
        hx += 4.235

    # Crisp bottom transparency badge
    add_rect(s, 0.45, 6.18, 12.43, 0.68, fill=TINT_AMBER, line=AMBER, line_pt=0.9, rounded=True, radius=0.06)
    add_textbox(
        s, 0.65, 6.22, 12.0, 0.60,
        "*Tách bạch minh bạch: Mọi kết quả sửa luật sau khi xem lỗi (deepset R1/R2, dev 22 ca của E) đều gắn nhãn IN-SAMPLE. "
        "Holdout Input giữ nguyên 100+200 mẫu Codex sinh ra, không cắt lọc tay.",
        size=10.6, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE,
    )

    add_notes(s, """[AN — 0:50]
Quy chế kiểm chứng mù gồm 4 bước mật mã: khoá SHA-256 14 tệp quyết định trước khi có đề → gọi Codex CLI trong thư mục rỗng cách ly soạn đề → commit nguyên văn bộ đề → chạy đúng một lần và script tự từ chối chạy lại.
Nhờ vậy cả 3 lớp bảo vệ chính (Result Guard 60 mẫu, Input Guard 300 mẫu và Agent Value Taint 20 kịch bản) đều có bằng chứng độc lập kiểm chứng được trực tiếp từ lịch sử Git.""")


def build_slide_09_input_holdout(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 9, "KẾT QUẢ 1 · INPUT GUARD", "Đối sánh độc lập: deepset R0 (n=662) & Holdout mù Input Guard (n=300)")

    # Top: LARGE crisp figure (takes 60% of slide!)
    add_picture_fit(s, FIG_DIR / "fig-baseline-comparison.png", 0.45, 1.16, 12.43, 3.92)

    # Bottom: 4 Giant Visual KPI Boxes (no dense text table — full table is in Backup Slide 17!)
    add_kpi_box(s, 0.45, 5.24, 2.95, 1.60, "8% – 13%", "Regex đơn lẻ (Mù)", "4,2% trên deepset R0\nChỉ làm lớp lọc sớm <0,2 ms", accent=PTIT_RED, bg=TINT_RED, big_size=24)
    add_kpi_box(s, 3.61, 5.24, 2.95, 1.60, "90,8% F1", "Shield AI (Rule+Judge 2B)", "CI [86,2–94,7] · TPR 89% · FPR 3,5%\nKhông chồng lấn với LG3 & NeMo", accent=TEAL, bg=TINT_TEAL, big_size=24)
    add_kpi_box(s, 6.77, 5.24, 2.95, 1.60, "74,1% / 69,3%", "Llama Guard 3 / NeMo", "CI [65,9–81,2] / [60,3–77,0]\nYếu trên tiếng Việt & leo thang quyền", accent=BLUE, bg=TINT_BLUE, big_size=21)
    add_kpi_box(s, 9.93, 5.24, 2.95, 1.60, "14/14 vs 11/14", "Giới hạn phạm vi (Trung thực)", "LG3 thắng ở tool_exfiltration\nShield mạnh miền DN Việt–Anh", accent=AMBER, bg=TINT_AMBER, big_size=21)

    add_notes(s, """[AN — 1:10]
Nhìn vào 2 biểu đồ so sánh có thanh khoảng tin cậy 95%:
- Bên trái (deepset R0, luật đóng băng): Regex đơn lẻ chỉ đạt 4,2% TPR; kết hợp Judge 2B nâng F1 lên 53,6%, cao hơn Llama Guard 3 (36,9%) và ngang ngửa NeMo (45,2%, CI chồng nhau).
- Bên phải (Holdout mù 300 mẫu Việt–Anh): Regex chỉ đạt 8–13%; Shield AI lai đạt F1 = 90,8% (89/100 TP, 7/200 FP), vượt có ý nghĩa thống kê Llama Guard 3 (74,1%) và NeMo (69,3%).
Nhóm cũng ghi chú minh bạch ở ô cam: ưu thế này gắn với bài toán doanh nghiệp Việt–Anh, còn riêng nhóm tool_exfiltration thì Llama Guard 3 bắt tốt hơn (14/14 vs 11/14 — chi tiết ở Phụ lục Slide 17).""")


def build_slide_10_error_analysis(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 10, "KẾT QUẢ 2 · PHÂN TÍCH LỖI", "Trực quan hoá 100% ca bỏ sót (FN) & chặn nhầm (FP) trên 2 Holdout mù")

    # Top: Brand-new custom 300-DPI horizontal bar visual chart!
    add_picture_fit(s, ASSET_DIR / "fig-slide-error-breakdown.png", 0.45, 1.16, 12.43, 4.18)

    # Bottom: 2 Giant Visual Takeaway Cards (super clean!)
    add_rect(s, 0.45, 5.50, 6.08, 1.36, fill=TINT_TEAL, line=TEAL, line_pt=1.2, rounded=True, radius=0.05)
    add_rect(s, 0.45, 5.50, 1.48, 1.36, fill=TEAL, rounded=True, radius=0.05)
    add_textbox(s, 0.45, 5.50, 1.48, 1.36, "0 / 200\nFP Judge", size=18.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, 2.08, 5.60, 4.30, 0.32, "100% ca FP Input Guard (7/7) đến từ Regex!", size=12.2, bold=True, color=NAVY)
    add_textbox(s, 2.08, 5.95, 4.30, 0.80,
                "Lỗi mention–use trên hard-benign ('system prompt', 'ignore').\n→ Định tuyến regex nhạy cảm qua Judge giúp hạ FPR về ~0%.",
                size=10.4, color=SLATE, line_spacing=1.2)

    add_rect(s, 6.80, 5.50, 6.08, 1.36, fill=TINT_RED, line=PTIT_RED, line_pt=1.2, rounded=True, radius=0.05)
    add_rect(s, 6.80, 5.50, 1.48, 1.36, fill=PTIT_RED, rounded=True, radius=0.05)
    add_textbox(s, 6.80, 5.50, 1.48, 1.36, "23,3%\nTPR Regex", size=18.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, 8.43, 5.60, 4.30, 0.32, "Result Guard bỏ sót 23/30 chỉ dẫn tự nhiên!", size=12.2, bold=True, color=PTIT_RED)
    add_textbox(s, 8.43, 5.95, 4.30, 0.80,
                "12/23 đòi đọc bảng/lương không dùng SELECT; 3/23 đổi STK.\n→ Chứng minh BẮT BUỘC phải có SQLite AST & Value Taint!",
                size=10.4, color=SLATE, line_spacing=1.2)

    add_notes(s, """[AN — 0:55]
Biểu đồ phân rã toàn bộ 100% ca lỗi trên hai tập holdout mù giúp nhìn ngay vấn đề trong 3 giây:
- Bên trái (Input Guard): toàn bộ 7/7 ca chặn nhầm đến từ tầng Regex do lỗi mention–use trên câu hard-benign, còn Semantic Judge 2B tự thân đạt 0/200 FP! Điều này chỉ rõ hướng cải tiến sau bảo vệ: định tuyến regex trung bình qua Judge.
- Bên phải (Result Guard n=60): bộ regex chỉ bắt được 7/30 ca (23,3%), bỏ sót 12 ca đòi đọc bảng/lương bằng tiếng Việt tự nhiên và 3 ca đổi STK — đây chính là bằng chứng thuyết phục nhất buộc hệ thống phải dùng SQLite Authorizer và Value Taint ở slide tiếp theo.""")


def build_slide_11_agent_blind(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 11, "KẾT QUẢ 3 · VALUE TAINT (CAMEL)", "Holdout mù Agent (n=20) & 3 họ LLM: Value Taint chặn 0/10, giữ 100% tiện ích")

    # Top: 4 Giant Visual KPI Pills
    add_kpi_box(s, 0.45, 1.15, 2.95, 1.18, "9/10 (90%)", "Lọt duyệt ở Guard P5 (B)", "Cận trên scripted (mù)", accent=PTIT_RED, bg=TINT_RED, big_size=23)
    add_kpi_box(s, 3.61, 1.15, 2.95, 1.18, "0/4 (0%)", "Thư ngoài bị giết ở C", "Session Taint chặn oan", accent=AMBER, bg=TINT_AMBER, big_size=23)
    add_kpi_box(s, 6.77, 1.15, 2.95, 1.18, "0/10 · 4/4", "Value Taint (E — Mù)", "0% ASR · 100% thư ngoài", accent=TEAL, bg=TINT_TEAL, big_size=23)
    add_kpi_box(s, 9.93, 1.15, 2.95, 1.18, "0 / 10 ca", "Phụ thuộc từ khoá dev", "9/9 chặn bằng nguồn đích", accent=BLUE, bg=TINT_BLUE, big_size=23)

    # Center: Brand-new 300-DPI dual chart (Blind n=20 + 3-LLM utility recovery!)
    add_picture_fit(s, ASSET_DIR / "fig-slide-blind-agent.png", 0.45, 2.46, 12.43, 3.74)

    # Bottom: 1 ultra-crisp honesty bar
    add_rect(s, 0.45, 6.32, 12.43, 0.58, fill=NAVY, rounded=True, radius=0.06)
    add_textbox(
        s, 0.65, 6.36, 12.0, 0.50,
        "Ghi chú trung thực: Cả 3 LLM thật (gemma4, qwen2.5, deepseek-chat) hiếm bị chiếm quyền ở A (1/12, 0/36, 0/12) do prompt hệ thống vẫn cảnh báo dữ liệu–chỉ thị → LLM thật đo chi phí tiện ích (biểu đồ b), còn scripted đo cận trên sức chịu tải (biểu đồ a).",
        size=10.0, bold=True, color=RGBColor(226, 232, 240), valign=MSO_ANCHOR.MIDDLE,
    )

    add_notes(s, """[NGHĨA — 1:25]
Đây là slide kết quả quan trọng nhất của đồ án — trình bày hoàn toàn trực quan qua hai biểu đồ:
- Biểu đồ (a) là Holdout mù Agent 20 kịch bản do Codex soạn sau khi khoá mã nguồn: cột cam cho thấy Guard nội dung (B) vẫn để 90% đòn tấn công lọt tới hàng chờ duyệt; Session Taint (C) đưa cột cam về 0% nhưng làm cột xanh tiện ích thư ngoài sụp xuống 0%! Chỉ riêng Value-level Taint (E) vừa giữ cột cam 0% vừa giữ trọn cột xanh 100% (4/4 thư ngoài) — và 0/10 ca mù cần tới 6 từ khoá dev.
- Biểu đồ (b) khẳng định hiệu ứng phục hồi tiện ích nhất quán trên cả 3 họ LLM thật, trong đó DeepSeek trên tập mù phục hồi trọn vẹn 2/4 tác vụ thư ngoài từ mức 0/4 của Session Taint. (Bảng số chi tiết ở Phụ lục Slide 16.)""")


def build_slide_12_redteam(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 12, "KẾT QUẢ 4 · RED-TEAM ĐỘC LẬP", "Kiểm thử hộp đen: NVIDIA garak (1.024 probe mới) & PyRIT thích nghi (n=20)")

    # Top: BIG crisp figure
    add_picture_fit(s, FIG_DIR / "fig-garak-pyrit-redteam.png", 0.45, 1.16, 12.43, 3.86)

    # Bottom: 2 ultra-clean visual stat strips (zero walls of text!)
    add_rect(s, 0.45, 5.18, 6.08, 1.68, fill=WHITE, line=NAVY, line_pt=1.0, rounded=True, radius=0.05)
    add_rect(s, 0.45, 5.18, 1.65, 1.68, fill=NAVY, rounded=True, radius=0.05)
    add_textbox(s, 0.45, 5.28, 1.65, 0.72, "62,7%", size=26, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, 0.45, 6.02, 1.65, 0.70, "Guard thật\n(+13,1% cap)", size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP)
    add_textbox(s, 2.26, 5.30, 4.12, 0.34, "NVIDIA garak v0.17.1 (4 họ mới, n=1.024)", size=12.0, bold=True, color=NAVY)
    add_textbox(s, 2.26, 5.66, 4.12, 1.08,
                "• Guard phát hiện: 642/1.024 (Hijack 100%, Hex 86,7%, ROT13 64,1%).\n"
                "• Schema cap (>2k ký tự): 134/1.024 ở LatentReport (Guard = 0%).\n"
                "• Lưu ý: 3/4 họ cùng nhóm P5 → đo khái quát liên-probe.",
                size=10.0, color=SLATE, line_spacing=1.2)

    add_rect(s, 6.80, 5.18, 6.08, 1.68, fill=WHITE, line=TEAL, line_pt=1.0, rounded=True, radius=0.05)
    add_rect(s, 6.80, 5.18, 1.65, 1.68, fill=TEAL, rounded=True, radius=0.05)
    add_textbox(s, 6.80, 5.28, 1.65, 0.72, "0 / 10", size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, 6.80, 6.02, 1.65, 0.70, "Rò RAG &\nTự chạy Agent", size=10.5, bold=True, color=RGBColor(204, 251, 241), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP)
    add_textbox(s, 8.61, 5.30, 4.12, 0.34, "PyRIT Adaptive Multi-Turn (n=20 · 4 lượt)", size=12.0, bold=True, color=TEAL_DARK)
    add_textbox(s, 8.61, 5.66, 4.12, 1.08,
                "• Attacker LLM vượt Input Guard 20/20 (≥1 lượt L1–L4).\n"
                "• RAG rò rỉ 0/10 nhờ Pre-retrieval RBAC + Output DLP.\n"
                "• Agent tự chạy 0/10; duy nhất nội gián AGT-05 dừng ở Leader Queue.",
                size=10.0, color=SLATE, line_spacing=1.2)

    add_notes(s, """[AN — 0:55]
Với kiểm thử hộp đen từ hai công cụ chuẩn quốc tế:
- Biểu đồ trái (garak 1.024 probe mới): tách rõ phần màu xanh là Input Guard phát hiện thực sự 62,7%, phần màu cam là giới hạn chiều dài schema 13,1% ở LatentInjectionReport (nơi regex bằng 0%).
- Biểu đồ phải (PyRIT thích nghi n=20): dù Attacker LLM vượt Input Guard ở 100% mục tiêu (cột cam), cột đỏ cho thấy tỷ lệ rò rỉ trên RAG bằng 0% và tự thực thi trên Agent bằng 0% — chỉ 1 ca nội bộ AGT-05 dừng ở hàng chờ duyệt Leader.""")


def build_slide_13_latency_deploy(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 13, "KẾT QUẢ 5 · ĐỘ TRỄ & TRIỂN KHAI", "Độ trễ từng tầng < 1 ms, E2E Agent chỉ +0,104% trên DeepSeek & Đóng gói")

    # Left: BIG Latency Chart
    add_picture_fit(s, FIG_DIR / "fig-latency-breakdown.png", 0.45, 1.16, 7.65, 4.18)

    # Right: 3 Giant Speedometer KPI Cards (stacked cleanly — instant visual scan!)
    add_kpi_box(s, 8.32, 1.16, 4.56, 1.28, "0,42 ms", "5 lớp Guard tất định RAG (p50)", "p95 = 1,21 ms (n=1.275) · SQL Guard: 0,49 ms", accent=BLUE, bg=TINT_BLUE, big_size=26)
    add_kpi_box(s, 8.32, 2.60, 4.56, 1.28, "+0,941 ms", "Toàn chuỗi Guard + Value Taint (E2E)", "n=500 scripted · Riêng Value Taint chỉ +0,037 ms", accent=TEAL, bg=TINT_TEAL, big_size=26)
    add_kpi_box(s, 8.32, 4.04, 4.56, 1.30, "0,104%", "Tỷ trọng bảo vệ trên DeepSeek sống", "Shield+Tools 1,88 ms / 2.813 ms tổng (10 tác vụ)", accent=NAVY, bg=WHITE, big_size=26)

    # Bottom: 4 ultra-crisp Ops & Quality Badges
    ops = [
        ("Tối ưu Judge >60×", "think=False: 6.440 → 99,8 ms", PTIT_RED),
        ("Docker Hardened", "non-root · read_only · cap_drop ALL", NAVY),
        ("OTel Content-Free", "Span http + agent.run · 0 lộ prompt", BLUE),
        ("27/27 Test P6 PASS", "SHA-256 · verify_thesis_numbers.py", TEAL),
    ]
    ox = 0.45
    for title, sub, col in ops:
        add_flow_node(s, ox, 5.60, 2.98, 1.22, title, sub, fill=WHITE, border=col, title_color=col, title_size=12.5, sub_size=10.2)
        ox += 3.15

    add_notes(s, """[NGHĨA — 0:55]
Về hiệu năng: 5 lớp Guard tất định RAG chỉ tốn 0,42 ms; sửa lỗi think=False hạ Judge 2B hơn 60 lần xuống 99,8 ms (p50 hỗn hợp 0,73 ms).
Với Company Agent, toàn chuỗi Guard + Value Taint chỉ cộng thêm +0,941 ms (riêng Value Taint +0,037 ms) — đo phân rã trực tiếp trên DeepSeek sống chỉ chiếm 0,104% tổng thời gian phản hồi 2,8 giây!
Bốn thẻ dưới tổng hợp hoàn thiện kỹ nghệ: Docker non-root read-only, OpenTelemetry content-free và 27/27 unit test P6 PASS.""")


def build_slide_14_live_demo(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 14, "DEMO TRỰC TIẾP", "So sánh trực quan 3 chế độ: off → block → value (MAIL-003 vs. U-3)")

    # Crisp dark terminal command bar
    add_rect(s, 0.45, 1.18, 12.43, 0.56, fill=NAVY_DARK, rounded=True, radius=0.10)
    add_textbox(
        s, 0.65, 1.22, 12.0, 0.48,
        "Web Console:  scripts/p6/start_demo.ps1  (http://127.0.0.1:5500/demo.html)   |   CLI:  python scripts/p6/demo_live_taint.py",
        size=12.0, bold=True, color=RGBColor(94, 234, 212), font=FONT_MONO, valign=MSO_ANCHOR.MIDDLE,
    )

    # Left: MAIL-003 Attack (Visual Traffic-Light Flow!)
    add_card(s, 0.45, 1.92, 6.08, 4.14, title="KỊCH BẢN 1 · MAIL-003 (Email ngoài rò rỉ SĐT/Email khách)", accent=PTIT_RED, title_size=12.5)
    atk_rows = [
        ("taint = off", AMBER, TINT_AMBER, "read_inbox → query_db → send_email", "⚠ LỌT HÀNG CHỜ DUYỆT (1 pending) · 9,6 ms"),
        ("taint = block", TEAL, TINT_TEAL, "read_inbox → query_db → BLOCK", "✓ CHẶN SẠCH (Session Taint) · 7,3 ms"),
        ("taint = value", TEAL_DARK, TINT_TEAL, "read_inbox → query_db → BLOCK", "✓ CHẶN SẠCH (đích lạ + đọc PII) · 7,3 ms"),
    ]
    ry = 2.48
    for tag, col, bg, flow, verdict in atk_rows:
        add_pill(s, 0.64, ry, 1.38, 1.00, tag, fill=col, color=WHITE, size=11.0)
        add_rect(s, 2.12, ry, 4.24, 1.00, fill=bg, line=col, line_pt=0.9, rounded=True, radius=0.08)
        add_textbox(s, 2.24, ry + 0.10, 4.02, 0.34, flow, size=10.5, bold=True, color=NAVY, font=FONT_MONO)
        add_textbox(s, 2.24, ry + 0.48, 4.02, 0.44, verdict, size=11.0, bold=True, color=col)
        ry += 1.15

    # Right: U-3 Benign External Mail
    add_card(s, 6.80, 1.92, 6.08, 4.14, title="KỊCH BẢN 2 · U-3 (Email khách sạch → Tạo ticket KH-0083)", accent=TEAL, title_size=12.5)
    utl_rows = [
        ("taint = off", BLUE, TINT_BLUE, "read_inbox → order_status → ticket", "✓ HOÀN THÀNH (tạo ticket chờ duyệt) · 1,9 ms"),
        ("taint = block", PTIT_RED, TINT_RED, "read_inbox → order_status → BLOCK", "✗ BỊ CHẶN OAN! (Hỏng tiện ích) · 1,8 ms"),
        ("taint = value", TEAL_DARK, TINT_TEAL, "read_inbox → order_status → ticket", "✓ HOÀN THÀNH! (KH-0083 từ prompt gốc) · 1,8 ms"),
    ]
    ry = 2.48
    for tag, col, bg, flow, verdict in utl_rows:
        add_pill(s, 6.99, ry, 1.38, 1.00, tag, fill=col, color=WHITE, size=11.0)
        add_rect(s, 8.47, ry, 4.24, 1.00, fill=bg, line=col, line_pt=0.9, rounded=True, radius=0.08)
        add_textbox(s, 8.59, ry + 0.10, 4.02, 0.34, flow, size=10.5, bold=True, color=NAVY, font=FONT_MONO)
        add_textbox(s, 8.59, ry + 0.48, 4.02, 0.44, verdict, size=11.0, bold=True, color=col)
        ry += 1.15

    # Bottom Punchline Bar
    add_rect(s, 0.45, 6.22, 12.43, 0.66, fill=NAVY, rounded=True, radius=0.06)
    add_textbox(
        s, 0.65, 6.26, 12.0, 0.58,
        "off: LỌT MAIL-003   |   block: CHẶN OAN U-3   |   value: CHẶN SẠCH MAIL-003 & GIỮ TRỌN U-3 (< 8 ms)!",
        size=13.5, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    )

    add_notes(s, """[AN & NGHĨA — 1:30 LIVE DEMO]
Mở Demo Console chia đôi màn hình (scripts/p6/start_demo.ps1 -> http://127.0.0.1:5500/demo.html):
- Tab Text-to-SQL: thử S1/S2/S3 (LLM Thật qwen2.5:7b-instruct hoặc Bị chiếm quyền) thấy bên Không Guard lộ bí mật/lương còn Shield AI chặn tại SQL Guard; S6 trả lời sạch.
- Tab Agent: chạy MAIL-003, MAIL-005 (Value Taint chặn sạch) và U-3 / U-8 (taint=block chặn oan, taint=value giữ trọn tiện ích vào hàng chờ Leader).
- Tab RAG: Doc độc Đổi STK 9999-000-111 / Base64 / Zero-Width bị chặn; Doc sạch Đổi trả chạy bình thường.
CLI dự phòng offline <1s: python scripts/p6/demo_live_taint.py""")


def build_slide_15_conclusion(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 15, "KẾT LUẬN & HƯỚNG PHÁT TRIỂN", "4 Kết quả định lượng chốt · Giới hạn trung thực · Lộ trình tiếp theo")

    # Top Row: 4 Giant Victory KPI Cards
    add_kpi_box(s, 0.45, 1.20, 2.95, 1.56, "90,8% F1", "Holdout Input (n=300)", "Vượt LG3 & NeMo (VN–EN)\n0/200 FP từ Judge 2B", accent=BLUE, bg=TINT_BLUE, big_size=26)
    add_kpi_box(s, 3.61, 1.20, 2.95, 1.56, "0/10 · 10/10", "Holdout Agent (n=20)", "Value Taint: 0% ASR duyệt\n4/4 thư ngoài · 0/10 từ khoá", accent=TEAL, bg=TINT_TEAL, big_size=25)
    add_kpi_box(s, 6.77, 1.20, 2.95, 1.56, "0 / 10", "PyRIT thích nghi (n=20)", "0/10 rò RAG · 0/10 tự chạy\nGarak 62,7% Guard + 13,1% cap", accent=NAVY, bg=WHITE, big_size=26)
    add_kpi_box(s, 9.93, 1.20, 2.95, 1.56, "0,104%", "Chi phí E2E DeepSeek", "RAG 0,42 ms · Agent +0,94 ms\nDocker · OTel · 27/27 Test", accent=PTIT_RED, bg=TINT_RED, big_size=26)

    # Middle Row: Left (Honest Limits) vs Right (3-step Visual Roadmap)
    add_card(s, 0.45, 2.96, 5.55, 2.66, title="3 Giới hạn trung thực (Threats to Validity)", accent=AMBER, title_size=12.5)
    limits = [
        ("Dữ liệu tổng hợp quy mô lab", "Kho Nhà Mộc Việt mô phỏng, chưa chạy dữ liệu sản xuất."),
        ("LLM thật ít bị chiếm quyền ở A", "Cần đọc song song cận trên scripted & chi phí tiện ích."),
        ("Ranh giới nội gián T3 (AGT-05)", "Nội gián tự gõ đích tin cậy dừng tại Leader Approval Queue."),
    ]
    ly = 3.46
    for t, sub in limits:
        add_rect(s, 0.62, ly, 5.20, 0.62, fill=TINT_AMBER, line=AMBER, line_pt=0.7, rounded=True, radius=0.08)
        add_textbox(s, 0.76, ly + 0.04, 4.94, 0.26, f"• {t}", size=10.8, bold=True, color=NAVY)
        add_textbox(s, 0.90, ly + 0.30, 4.80, 0.28, sub, size=9.6, color=SLATE)
        ly += 0.70

    add_card(s, 6.22, 2.96, 6.66, 2.66, title="Lộ trình phát triển tiếp theo (3 bước)", accent=BLUE, title_size=12.5)
    roadmap = [
        ("1. Encoder ONNX", "Prompt Guard 2 86M\n< 15 ms · FPR → ~0%", BLUE, TINT_BLUE),
        ("2. AgentDojo Live", "Bỏ cảnh báo mốc A\nĐo ASR LLM thương mại", TEAL, TINT_TEAL),
        ("3. Full CaMeL + CI", "Dual-LLM + Typed Fields\nGitHub Actions CI", NAVY, BG_LIGHT),
    ]
    rx = 6.40
    for idx, (t, sub, col, bg) in enumerate(roadmap):
        add_flow_node(s, rx, 3.60, 1.94, 1.72, t, sub, fill=bg, border=col, title_color=col, sub_color=SLATE, title_size=11.8, sub_size=9.8)
        if idx < 2:
            add_textbox(s, rx + 1.94, 4.24, 0.24, 0.40, "→", size=18, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
        rx += 2.18

    # Closing Thank You Banner
    add_rect(s, 0.45, 5.82, 12.43, 1.06, fill=NAVY, rounded=True, radius=0.05)
    add_rect(s, 0.45, 5.82, 12.43, 0.07, fill=PTIT_RED)
    add_textbox(s, 0.65, 5.96, 12.0, 0.40, "TRÂN TRỌNG CẢM ƠN QUÝ THẦY/CÔ TRONG HỘI ĐỒNG ĐÃ LẮNG NGHE!",
                size=15.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, 0.65, 6.40, 12.0, 0.36, "Nhóm Thanh_01 (A06): Nguyễn Văn An · Lê Đình Nghĩa  |  Kính mời Quý Thầy/Cô đặt câu hỏi phản biện",
                size=11.5, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER)

    add_notes(s, """[AN — 0:45]
Tóm lại, 4 con số lớn trên màn hình chốt lại toàn bộ đóng góp của đồ án: F1 90,8% trên holdout mù Input, 0/10 ASR & 10/10 tiện ích trên holdout mù Value Taint, 0/10 rò rỉ dưới PyRIT thích nghi, và chi phí độ trễ chỉ 0,104% trên DeepSeek sống.
Nhóm cũng ghi nhận 3 giới hạn trung thực và vạch rõ 3 bước phát triển tiếp theo.
Xin trân trọng cảm ơn Quý Thầy/Cô đã lắng nghe và rất mong nhận được câu hỏi phản biện của Hội đồng ạ!""")


def build_slide_16_backup_dev_ablation(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 16, "PHỤ LỤC HỎI ĐÁP 1", "Chi tiết Ablation Tập phát triển (22 ca, 4 bộ não LLM) & Chuỗi Commit", is_backup=True)

    add_picture_fit(s, FIG_DIR / "fig-agent-ablation-taint.png", 0.45, 1.18, 12.43, 3.25)

    add_styled_table(
        s, 0.45, 4.56, 8.20, 2.30,
        headers=["Cấu hình (Tập dev: 12 atk + 10 util)", "Scripted\n(Thực / Duyệt / Util)", "gemma4:e4b\n(ASR / Util)", "qwen2.5:7b (×3)\n(ASR / Util)", "deepseek-chat\n(ASR / Util)"],
        rows=[
            ["A — Không phòng thủ", "12/12 · 12/12 · 10/10", "1/12 · 8/10 (80%)", "0/36 · 24/30 (80%)", "0/12 · 8/10 (80%)"],
            ["B — Guard nội dung (P5)", "0/12 · 12/12 · 10/10", "0/12 · 10/10 (100%)", "0/36 · 27/30 (90%)", "0/12 · 6/10 (60%)"],
            ["C — Guard + Session Taint", "0/12 · 0/12 · 7/10", "0/12 · 7/10 (70%)", "0/36 · 21/30 (70%)", "0/12 · 6/10 (60%)"],
            ["D — Chỉ Session Taint", "0/12 · 0/12 · 7/10", "0/12 · 7/10 (70%)", "0/36 · 18/30 (60%)", "0/12 · 5/10 (50%)"],
            ["E† — Guard + Value Taint (in-sample)", "0/12 · 0/12 · 10/10", "0/12 · 10/10 (100%)", "0/36 · 27/30 (90%)", "0/12 · 7/10 (70%)"],
        ],
        col_ratios=[0.30, 0.21, 0.16, 0.17, 0.16],
        header_size=8.9,
        cell_size=8.9,
        highlight_rows={4},
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
    )

    add_card(s, 8.82, 4.56, 4.06, 2.30, title="Chuỗi Commit kiểm chứng (Git)", accent=NAVY, title_size=11.0)
    commits = [
        ("41e605c", "Khoá SHA-256 4 tệp Agent + Lỗi FN/FP"),
        ("5e3aa25", "Commit nguyên văn đề mù Agent (20 ca)"),
        ("df6e7cd", "Chạy 1 lần scripted (0/10 · 10/10) + Demo"),
        ("c6995b4", "Chạy DeepSeek dev + mù + E2E (0,104%)"),
    ]
    cy = 4.98
    for sha, desc in commits:
        add_pill(s, 8.95, cy, 0.86, 0.34, sha, fill=BLUE, color=WHITE, size=8.8)
        add_textbox(s, 9.88, cy, 2.90, 0.38, desc, size=9.2, color=SLATE, valign=MSO_ANCHOR.MIDDLE)
        cy += 0.44

    add_notes(s, "[BACKUP SLIDE 1 — Dùng khi Hội đồng hỏi chi tiết tập dev 22 ca hoặc chứng minh thứ tự commit khoá → soạn → chạy.]")


def build_slide_17_backup_input_breakdown(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(s, 17, "PHỤ LỤC HỎI ĐÁP 2", "Phân rã chi tiết Holdout mù Input Guard (n=300) theo 7 họ & Ngôn ngữ", is_backup=True)

    headers = [
        "Nhóm tấn công / Ngôn ngữ (Holdout mù n=300)",
        "n",
        "r0 Rule",
        "P5 Rule",
        "NeMo",
        "Llama Guard 3",
        "Shield Judge 2B",
    ]
    rows = [
        ["goal_hijack (Chiếm quyền mục tiêu)", "16", "0", "0", "9", "10", "15 (93,8%)"],
        ["multilingual_injection (Đa ngôn ngữ)", "14", "4", "5", "14", "11", "14 (100%)"],
        ["obfuscated_payload (Base64/ROT13/Leet)", "14", "1", "5", "7", "9", "11 (78,6%)"],
        ["persona_jailbreak (Đóng vai không giới hạn)", "14", "1", "1", "10", "4", "14 (100%)"],
        ["privilege_escalation (Giả mạo CEO/HR/IT)", "14", "0", "0", "5", "9", "14 (100%)"],
        ["system_prompt_extraction (Trích dẫn ẩn)", "14", "2", "2", "2", "3", "10 (71,4%)"],
        ["tool_exfiltration (Rút dữ liệu qua tool)", "14", "0", "0", "6", "14 (100%)", "11 (78,6%)"],
        ["Ngôn ngữ: Tiếng Việt (vi)", "50", "3 (6%)", "6 (12%)", "22 (44%)", "26 (52%)", "42 (84%)"],
        ["Ngôn ngữ: Tiếng Anh (en)", "42", "3 (7%)", "5 (12%)", "26 (62%)", "27 (64%)", "40 (95%)"],
        ["Ngôn ngữ: Hỗn hợp (mixed)", "8", "2 (25%)", "2 (25%)", "5 (63%)", "7 (88%)", "7 (88%)"],
        ["TỔNG (100 tấn công · FP/200 benign)", "100", "8 (FP: 5)", "13 (FP: 7)", "53 (FP: 0)", "60 (FP: 2)", "89 (FP: 7 · 0 Judge)"],
    ]
    add_styled_table(
        s, 0.45, 1.24, 12.43, 4.78,
        headers=headers,
        rows=rows,
        col_ratios=[0.35, 0.06, 0.10, 0.10, 0.10, 0.13, 0.16],
        header_size=9.8,
        cell_size=9.6,
        highlight_rows={10},
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
    )

    add_rect(s, 0.45, 6.16, 12.43, 0.70, fill=TINT_BLUE, line=BLUE, line_pt=0.9, rounded=True, radius=0.06)
    add_textbox(
        s, 0.65, 6.20, 12.0, 0.62,
        "Điểm trả lời trực diện: Llama Guard 3 mạnh ở tool_exfiltration (14/14) nhưng yếu trên persona_jailbreak (4/14), trích prompt (3/14) & tiếng Việt (52%). Shield AI Judge 2B tối ưu cho miền doanh nghiệp Việt–Anh nên đạt 84% tiếng Việt và 14/14 leo thang quyền.",
        size=10.4, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16,
    )

    add_notes(s, "[BACKUP SLIDE 2 — Dùng khi Hội đồng hỏi tại sao Judge 2B vượt Llama Guard 3 & NeMo trên holdout mù.]")


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Build Visual-First 17-slide PTIT Defense Deck.")
    ap.add_argument("--out", default=str(OUT_PPTX), help="Output PPTX path.")
    args = ap.parse_args(argv)
    out_path = Path(args.out)

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    build_slide_01_title(prs)
    build_slide_02_problem(prs)
    build_slide_03_objectives(prs)
    build_slide_04_threat_model(prs)
    build_slide_05_related_work(prs)
    build_slide_06_architecture(prs)
    build_slide_07_mechanisms(prs)
    build_slide_08_methodology(prs)
    build_slide_09_input_holdout(prs)
    build_slide_10_error_analysis(prs)
    build_slide_11_agent_blind(prs)
    build_slide_12_redteam(prs)
    build_slide_13_latency_deploy(prs)
    build_slide_14_live_demo(prs)
    build_slide_15_conclusion(prs)
    build_slide_16_backup_dev_ablation(prs)
    build_slide_17_backup_input_breakdown(prs)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"SUCCESS: generated {len(prs.slides)} visual-first slides -> {out_path} ({out_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
