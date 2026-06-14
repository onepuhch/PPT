"""
KakaoBank 비즈니스 보고 PPT 빌더
디자인 기준: Apple 스타일 절제 + 한국 기업 보고 밀도
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import config

# ── 컬러 팔레트 ────────────────────────────────────────────────────────
INK        = RGBColor(0x1D, 0x1D, 0x1F)
BODY_GRAY  = RGBColor(0x33, 0x33, 0x33)
MUTED      = RGBColor(0x6E, 0x6E, 0x73)
CANVAS     = RGBColor(0xF5, 0xF5, 0xF7)
HAIRLINE   = RGBColor(0xE5, 0xE5, 0xEA)
BLUE       = RGBColor(0x00, 0x66, 0xCC)
BLUE_LIGHT = RGBColor(0xE8, 0xF0, 0xFD)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Pretendard"   # 없으면 PowerPoint가 자동 대체

# ── 슬라이드 치수 (16:9, 13.333" × 7.5") ──────────────────────────────
W = Inches(13.333)
H = Inches(7.5)

# ── 레이아웃 상수 ──────────────────────────────────────────────────────
LM     = Inches(0.6)        # 좌 여백
RM     = Inches(0.6)        # 우 여백
TM     = Inches(0.4)        # 상 여백
CW     = W - LM - RM       # 콘텐츠 폭
BODY_Y = Inches(1.75)       # 본문 시작 Y
BODY_H = Inches(4.9)        # 본문 높이
FOOT_Y = Inches(7.05)       # 푸터 Y


# ── 헬퍼 ───────────────────────────────────────────────────────────────

def _rect(slide, x, y, w, h, fill=WHITE, border=None):
    shape = slide.shapes.add_shape(1, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if border:
        shape.line.color.rgb = border
        shape.line.width = Pt(0.75)
    else:
        shape.line.fill.background()
    return shape


def _textbox(slide, x, y, w, h, text="", size=12, bold=False,
             color=INK, align=PP_ALIGN.LEFT, italic=False):
    shape = slide.shapes.add_textbox(x, y, w, h)
    tf = shape.text_frame
    tf.word_wrap = True
    shape.fill.background()
    shape.line.fill.background()
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return shape


def _add_logo(slide, logo_path):
    if logo_path and os.path.exists(logo_path):
        ext = os.path.splitext(logo_path)[1].lower()
        if ext in {".png", ".jpg", ".jpeg"}:
            try:
                slide.shapes.add_picture(
                    logo_path,
                    W - RM - Inches(1.5), TM,
                    Inches(1.5), Inches(0.55),
                )
            except Exception:
                pass


def _add_header(slide, chapter, title, subtitle, logo_path):
    if chapter:
        _textbox(slide, LM, TM, CW * 0.8, Inches(0.28),
                 text=chapter, size=12, bold=True, color=BLUE)

    title_y = TM + (Inches(0.3) if chapter else 0)
    _textbox(slide, LM, title_y, CW * 0.82, Inches(0.65),
             text=title, size=30, bold=True, color=INK)

    if subtitle:
        _textbox(slide, LM, title_y + Inches(0.62), CW * 0.82, Inches(0.35),
                 text=subtitle, size=14, color=MUTED)

    # 구분선 (얇은 사각형으로 구현)
    _rect(slide, LM, Inches(1.55), CW, Inches(0.02), fill=HAIRLINE)

    _add_logo(slide, logo_path)


def _add_footer(slide, page_num=None):
    if page_num is not None:
        _textbox(slide, W - RM - Inches(0.6), FOOT_Y, Inches(0.6), Inches(0.3),
                 text=str(page_num), size=8, color=MUTED, align=PP_ALIGN.RIGHT)


def _add_table(slide, x, y, w, headers, rows):
    if not headers and not rows:
        return
    n_cols = len(headers) if headers else (len(rows[0]) if rows else 1)
    n_rows = len(rows) + (1 if headers else 0)
    if n_rows == 0 or n_cols == 0:
        return

    row_h = Inches(0.34)
    table = slide.shapes.add_table(n_rows, n_cols, x, y, w, n_rows * row_h).table

    def _style_cell(cell, text, bold=False, bg=WHITE):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.clear()
        run = p.add_run()
        run.text = str(text)
        run.font.name = FONT
        run.font.size = Pt(10)
        run.font.bold = bold
        run.font.color.rgb = INK

    if headers:
        for j, h in enumerate(headers[:n_cols]):
            _style_cell(table.cell(0, j), h, bold=True, bg=CANVAS)

    for i, row in enumerate(rows):
        r = i + (1 if headers else 0)
        bg = RGBColor(0xFA, 0xFA, 0xFA) if i % 2 else WHITE
        for j, val in enumerate(row[:n_cols]):
            _style_cell(table.cell(r, j), val, bg=bg)


# ── 슬라이드 빌더 ──────────────────────────────────────────────────────

def build_cover(slide, data: dict, logo_path=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    _add_logo(slide, logo_path)

    # 파란색 액센트 바
    _rect(slide, LM, Inches(3.55), Inches(0.9), Inches(0.05), fill=BLUE)

    _textbox(slide, LM, Inches(2.4), CW, Inches(1.1),
             text=data.get("title", ""), size=38, bold=True, color=INK)
    _textbox(slide, LM, Inches(3.65), CW, Inches(0.5),
             text=data.get("subtitle", ""), size=17, color=MUTED)

    info = "  |  ".join(filter(None, [data.get("author"), data.get("date")]))
    if info:
        _textbox(slide, LM, Inches(6.8), CW, Inches(0.4),
                 text=info, size=11, color=MUTED)


def build_executive_summary(slide, data: dict, logo_path=None, page_num=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    _add_header(slide, data.get("chapter", "Executive Summary"),
                data.get("title", ""), data.get("subtitle", ""), logo_path)

    messages = data.get("key_messages", [])
    n = max(len(messages), 1)
    gap = Inches(0.25)
    card_w = (CW - gap * (n - 1)) / n

    for i, msg in enumerate(messages):
        x = LM + i * (card_w + gap)
        _rect(slide, x, BODY_Y, card_w, Inches(3.4), fill=CANVAS)
        _rect(slide, x, BODY_Y, card_w, Inches(0.06), fill=BLUE)       # 상단 파란 바
        _textbox(slide, x + Inches(0.18), BODY_Y + Inches(0.12),
                 card_w - Inches(0.36), Inches(0.3),
                 text=f"0{i + 1}", size=12, bold=True, color=BLUE)
        _textbox(slide, x + Inches(0.18), BODY_Y + Inches(0.48),
                 card_w - Inches(0.36), Inches(2.7),
                 text=msg, size=13, color=INK)

    if data.get("implications"):
        iy = BODY_Y + Inches(3.6)
        _rect(slide, LM, iy, CW, Inches(0.95), fill=BLUE_LIGHT, border=BLUE)
        _textbox(slide, LM + Inches(0.15), iy + Inches(0.08),
                 Inches(0.8), Inches(0.28), text="시사점", size=10, bold=True, color=BLUE)
        _textbox(slide, LM + Inches(0.15), iy + Inches(0.38),
                 CW - Inches(0.3), Inches(0.45),
                 text=data.get("implications"), size=12, color=INK)

    _add_footer(slide, page_num)


def build_analysis(slide, data: dict, logo_path=None, page_num=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    _add_header(slide, data.get("chapter", ""), data.get("title", ""),
                data.get("subtitle", ""), logo_path)

    left_w = CW * 0.42
    right_x = LM + left_w + Inches(0.3)
    right_w = CW - left_w - Inches(0.3)

    # 인사이트 박스 (왼쪽 상단)
    insight = data.get("insight", "")
    if insight:
        _rect(slide, LM, BODY_Y, left_w, Inches(1.05), fill=BLUE_LIGHT)
        _rect(slide, LM, BODY_Y, Inches(0.06), Inches(1.05), fill=BLUE)
        _textbox(slide, LM + Inches(0.14), BODY_Y + Inches(0.08),
                 left_w - Inches(0.2), Inches(0.9),
                 text=insight, size=13, bold=True, color=INK)

    # 불릿 (왼쪽 하단)
    by = BODY_Y + Inches(1.15)
    for bullet in data.get("bullets", []):
        _textbox(slide, LM + Inches(0.1), by, left_w - Inches(0.15), Inches(0.55),
                 text=f"• {bullet}", size=12, color=BODY_GRAY)
        by += Inches(0.58)

    # 표 (오른쪽)
    table_data = data.get("table")
    if table_data:
        _add_table(slide, right_x, BODY_Y, right_w,
                   table_data.get("headers", []), table_data.get("rows", []))

    # 시사점 (하단)
    impl = data.get("implication", "")
    if impl:
        iy = Inches(6.5)
        _rect(slide, LM, iy, CW, Inches(0.62), fill=CANVAS)
        _textbox(slide, LM + Inches(0.15), iy + Inches(0.05),
                 Inches(0.8), Inches(0.3), text="시사점", size=10, bold=True, color=BLUE)
        _textbox(slide, LM + Inches(1.05), iy + Inches(0.05),
                 CW - Inches(1.2), Inches(0.5), text=impl, size=11, color=INK)

    _add_footer(slide, page_num)


def build_kpi(slide, data: dict, logo_path=None, page_num=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    _add_header(slide, data.get("chapter", ""), data.get("title", ""),
                data.get("subtitle", ""), logo_path)

    metrics = data.get("metrics", [])
    n = max(len(metrics), 1)
    gap = Inches(0.22)
    card_w = (CW - gap * (n - 1)) / n

    for i, m in enumerate(metrics):
        x = LM + i * (card_w + gap)
        _rect(slide, x, BODY_Y, card_w, Inches(2.1), fill=CANVAS)
        val = m.get("value", "") + (f" {m.get('unit')}" if m.get("unit") else "")
        _textbox(slide, x + Inches(0.15), BODY_Y + Inches(0.18),
                 card_w - Inches(0.3), Inches(0.85),
                 text=val, size=26, bold=True, color=INK)
        _textbox(slide, x + Inches(0.15), BODY_Y + Inches(1.05),
                 card_w - Inches(0.3), Inches(0.32),
                 text=m.get("label", ""), size=11, color=MUTED)
        if m.get("delta"):
            _textbox(slide, x + Inches(0.15), BODY_Y + Inches(1.45),
                     card_w - Inches(0.3), Inches(0.3),
                     text=m["delta"], size=11, bold=True, color=BLUE)

    if data.get("interpretation"):
        _textbox(slide, LM, BODY_Y + Inches(2.3), CW, Inches(2.0),
                 text=data["interpretation"], size=13, color=BODY_GRAY)

    _add_footer(slide, page_num)


def build_issue(slide, data: dict, logo_path=None, page_num=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    _add_header(slide, data.get("chapter", ""), data.get("title", ""),
                data.get("subtitle", ""), logo_path)

    if data.get("issue_statement"):
        _rect(slide, LM, BODY_Y, CW, Inches(0.78), fill=BLUE_LIGHT, border=BLUE)
        _textbox(slide, LM + Inches(0.15), BODY_Y + Inches(0.1),
                 CW - Inches(0.3), Inches(0.6),
                 text=data["issue_statement"], size=14, bold=True, color=INK)

    items = data.get("items", [])
    n = max(len(items), 1)
    gap = Inches(0.2)
    item_w = (CW - gap * (n - 1)) / n
    iy = BODY_Y + Inches(0.95)

    for i, item in enumerate(items):
        x = LM + i * (item_w + gap)
        _rect(slide, x, iy, item_w, Inches(3.1), fill=CANVAS)
        _textbox(slide, x + Inches(0.1), iy + Inches(0.1),
                 item_w - Inches(0.2), Inches(0.3),
                 text=item.get("category", ""), size=11, bold=True, color=BLUE)
        _textbox(slide, x + Inches(0.1), iy + Inches(0.48),
                 item_w - Inches(0.2), Inches(2.4),
                 text=item.get("content", ""), size=12, color=INK)

    if data.get("response"):
        ry = iy + Inches(3.25)
        _textbox(slide, LM, ry, CW, Inches(0.55),
                 text=f"대응방안: {data['response']}", size=12, color=BODY_GRAY)

    _add_footer(slide, page_num)


def build_roadmap(slide, data: dict, logo_path=None, page_num=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    _add_header(slide, data.get("chapter", ""), data.get("title", ""),
                data.get("subtitle", ""), logo_path)

    phases = data.get("phases", [])
    n = max(len(phases), 1)
    gap = Inches(0.2)
    ph_w = (CW - gap * (n - 1)) / n

    for i, ph in enumerate(phases):
        x = LM + i * (ph_w + gap)
        status = ph.get("status", "예정")
        bg = BLUE_LIGHT if status == "완료" else CANVAS
        _rect(slide, x, BODY_Y, ph_w, Inches(3.8), fill=bg)
        _rect(slide, x, BODY_Y, ph_w, Inches(0.06), fill=BLUE)
        _textbox(slide, x + Inches(0.12), BODY_Y + Inches(0.1),
                 ph_w - Inches(0.24), Inches(0.3),
                 text=ph.get("name", ""), size=13, bold=True, color=INK)
        _textbox(slide, x + Inches(0.12), BODY_Y + Inches(0.42),
                 ph_w - Inches(0.24), Inches(0.25),
                 text=ph.get("period", ""), size=10, color=BLUE)
        dy = BODY_Y + Inches(0.75)
        for d in ph.get("deliverables", []):
            _textbox(slide, x + Inches(0.12), dy, ph_w - Inches(0.24), Inches(0.48),
                     text=f"• {d}", size=11, color=BODY_GRAY)
            dy += Inches(0.5)

    if data.get("note"):
        _textbox(slide, LM, BODY_Y + Inches(4.0), CW, Inches(0.5),
                 text=data["note"], size=11, color=MUTED, italic=True)

    _add_footer(slide, page_num)


def build_chapter_divider(slide, data: dict, logo_path=None, **_):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = CANVAS
    _add_logo(slide, logo_path)
    _rect(slide, LM, Inches(2.9), Inches(0.06), Inches(1.1), fill=BLUE)
    if data.get("chapter_number"):
        _textbox(slide, LM + Inches(0.2), Inches(2.9), CW, Inches(0.38),
                 text=f"Chapter {data['chapter_number']}", size=13, bold=True, color=BLUE)
    _textbox(slide, LM + Inches(0.2), Inches(3.35), CW, Inches(1.0),
             text=data.get("chapter_title", ""), size=34, bold=True, color=INK)
    if data.get("description"):
        _textbox(slide, LM + Inches(0.2), Inches(4.45), CW, Inches(0.45),
                 text=data["description"], size=15, color=MUTED)


# ── 유형 → 빌더 매핑 ──────────────────────────────────────────────────
_BUILDERS = {
    "cover":             build_cover,
    "executive_summary": build_executive_summary,
    "analysis":          build_analysis,
    "kpi":               build_kpi,
    "issue":             build_issue,
    "roadmap":           build_roadmap,
    "chapter_divider":   build_chapter_divider,
}


# ── 메인 ──────────────────────────────────────────────────────────────

def build_presentation(plan: dict, output_path: str, logo_path: str | None = None):
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    logo = logo_path or config.LOGO_PATH
    if not (logo and os.path.exists(logo)):
        logo = None

    content_page = 0
    for slide_data in plan.get("slides", []):
        slide_type = slide_data.get("type", "analysis")
        slide = prs.slides.add_slide(blank)
        builder = _BUILDERS.get(slide_type, build_analysis)

        if slide_type in {"cover", "chapter_divider"}:
            builder(slide, slide_data, logo_path=logo)
        else:
            content_page += 1
            builder(slide, slide_data, logo_path=logo, page_num=content_page)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    prs.save(output_path)
    print(f"\n✓ PPT 저장 완료: {output_path}")
    print(f"  슬라이드 수: {len(plan.get('slides', []))}장")
