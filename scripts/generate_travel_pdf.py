#!/usr/bin/env python3
"""Generate a well-formatted travel itinerary PDF from JSON input."""

import json
import sys
import os
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        PageBreak, HRFlowable
    )
    from reportlab.platypus.flowables import KeepTogether
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
except ImportError:
    print("ERROR: reportlab not installed. Run: pip install reportlab", file=sys.stderr)
    sys.exit(1)


def register_chinese_font():
    """Try to register a Chinese-capable font."""
    font_paths = [
        # macOS
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        # Linux
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        # Windows
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                pdfmetrics.registerFont(TTFont("ChineseFont", fp, subfontIndex=0))
                pdfmetrics.registerFont(TTFont("ChineseFontBold", fp, subfontIndex=0))
                return "ChineseFont"
            except Exception:
                continue
    return "Helvetica"


FONT_NAME = register_chinese_font()
FONT_BOLD = FONT_NAME if "Chinese" in FONT_NAME else "Helvetica-Bold"

# Color palette
COLOR_PRIMARY = HexColor("#2C3E50")
COLOR_ACCENT = HexColor("#3498DB")
COLOR_LIGHT_BG = HexColor("#ECF0F1")
COLOR_WHITE = HexColor("#FFFFFF")
COLOR_TEXT = HexColor("#2C3E50")
COLOR_MUTED = HexColor("#7F8C8D")

PAGE_W, PAGE_H = A4


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "TitleCN", fontName=FONT_BOLD, fontSize=24, leading=30,
        textColor=COLOR_PRIMARY, alignment=1, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        "SubtitleCN", fontName=FONT_NAME, fontSize=12, leading=16,
        textColor=COLOR_MUTED, alignment=1, spaceAfter=20
    ))
    styles.add(ParagraphStyle(
        "H1CN", fontName=FONT_BOLD, fontSize=16, leading=22,
        textColor=COLOR_PRIMARY, spaceBefore=16, spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        "H2CN", fontName=FONT_BOLD, fontSize=13, leading=18,
        textColor=COLOR_ACCENT, spaceBefore=12, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        "BodyCN", fontName=FONT_NAME, fontSize=10, leading=16,
        textColor=COLOR_TEXT, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        "SmallCN", fontName=FONT_NAME, fontSize=9, leading=13,
        textColor=COLOR_MUTED
    ))
    styles.add(ParagraphStyle(
        "DayTitle", fontName=FONT_BOLD, fontSize=13, leading=18,
        textColor=COLOR_WHITE, backColor=COLOR_ACCENT,
        spaceBefore=14, spaceAfter=6, leftIndent=8
    ))
    return styles


def hr():
    return HRFlowable(width="100%", thickness=0.5, color=COLOR_LIGHT_BG, spaceAfter=8, spaceBefore=4)


def make_info_table(data, styles):
    """Create a summary info table (key-value pairs)."""
    rows = []
    for k, v in data.items():
        rows.append([
            Paragraph(f"<b>{k}</b>", styles["BodyCN"]),
            Paragraph(v, styles["BodyCN"])
        ])
    t = Table(rows, colWidths=[100, 380])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), COLOR_LIGHT_BG),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


def make_expense_table(items, styles):
    """Create an expense breakdown table."""
    header = [
        Paragraph("<b>项目</b>", styles["BodyCN"]),
        Paragraph("<b>预估费用</b>", styles["BodyCN"]),
        Paragraph("<b>备注</b>", styles["BodyCN"]),
    ]
    rows = [header]
    total = 0
    for item in items:
        try:
            amount = float(item.get("amount", 0))
        except (ValueError, TypeError):
            amount = 0
        total += amount
        rows.append([
            Paragraph(item.get("category", ""), styles["BodyCN"]),
            Paragraph(f"¥{amount:,.0f}", styles["BodyCN"]),
            Paragraph(item.get("note", ""), styles["SmallCN"]),
        ])
    rows.append([
        Paragraph("<b>合计</b>", styles["BodyCN"]),
        Paragraph(f"<b>¥{total:,.0f}</b>", styles["BodyCN"]),
        Paragraph("", styles["SmallCN"]),
    ])
    t = Table(rows, colWidths=[140, 100, 240])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
        ("BACKGROUND", (0, -1), (-1, -1), COLOR_LIGHT_BG),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_LIGHT_BG),
    ]))
    return t


def build_day_block(day, styles):
    """Build a single day's itinerary block."""
    elements = []
    elements.append(Paragraph(f"Day {day['day']}: {day.get('title', '')}", styles["DayTitle"]))
    elements.append(Spacer(1, 4))

    if day.get("theme"):
        elements.append(Paragraph(f"<i>主题：{day['theme']}</i>", styles["SmallCN"]))

    schedule = day.get("schedule", [])
    for slot in schedule:
        time_str = slot.get("time", "")
        activity = slot.get("activity", "")
        detail = slot.get("detail", "")
        text = f"<b>{time_str}</b>  {activity}"
        if detail:
            text += f"<br/>&nbsp;&nbsp;&nbsp;&nbsp;<font color='#7F8C8D'>{detail}</font>"
        elements.append(Paragraph(text, styles["BodyCN"]))

    if day.get("tips"):
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(f"<font color='#E74C3C'>Tips: {day['tips']}</font>", styles["SmallCN"]))

    return KeepTogether(elements)


def generate_pdf(data: dict, output_path: str):
    """
    Generate a travel itinerary PDF.

    Expected JSON structure:
    {
        "title": "旅行计划标题",
        "destination": "目的地",
        "duration": "X天Y晚",
        "dates": "2025-06-01 ~ 2025-06-07",
        "style": "热门线路 / 深度文化 / ...",
        "budget": 8000,
        "overview": "行程概览文字...",
        "info": {"出发地": "北京", "交通方式": "飞机+高铁", ...},
        "days": [
            {
                "day": 1,
                "title": "抵达与初探",
                "theme": "城市初印象",
                "schedule": [
                    {"time": "08:00-10:00", "activity": "飞往目的地", "detail": "CA1234 北京→目的地"},
                    ...
                ],
                "tips": "注意事项..."
            },
            ...
        ],
        "expenses": [
            {"category": "机票", "amount": 3000, "note": "往返含税"},
            ...
        ],
        "attractions": ["景点A", "景点B", ...],
        "food_recommendations": ["美食1 - 推荐理由", ...],
        "notes": ["注意事项1", ...]
    }
    """
    styles = build_styles()
    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=25*mm, rightMargin=25*mm,
        topMargin=20*mm, bottomMargin=20*mm
    )
    story = []

    # ---- Title page / header ----
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph(data.get("title", "旅行计划"), styles["TitleCN"]))
    subtitle_parts = []
    if data.get("destination"):
        subtitle_parts.append(data["destination"])
    if data.get("duration"):
        subtitle_parts.append(data["duration"])
    if data.get("dates"):
        subtitle_parts.append(data["dates"])
    story.append(Paragraph(" | ".join(subtitle_parts), styles["SubtitleCN"]))
    story.append(hr())

    # ---- Overview ----
    if data.get("overview"):
        story.append(Paragraph("行程概览", styles["H1CN"]))
        story.append(Paragraph(data["overview"], styles["BodyCN"]))
        story.append(Spacer(1, 6))

    # ---- Key info table ----
    if data.get("info"):
        story.append(make_info_table(data["info"], styles))
        story.append(Spacer(1, 10))

    # ---- Attractions overview ----
    if data.get("attractions"):
        story.append(Paragraph("核心景点", styles["H1CN"]))
        story.append(Paragraph("、".join(data["attractions"]), styles["BodyCN"]))
        story.append(Spacer(1, 6))

    # ---- Day-by-day itinerary ----
    story.append(PageBreak())
    story.append(Paragraph("每日行程", styles["H1CN"]))
    story.append(hr())

    for day in data.get("days", []):
        block = build_day_block(day, styles)
        story.append(block)
        story.append(Spacer(1, 2))

    # ---- Food recommendations ----
    if data.get("food_recommendations"):
        story.append(PageBreak())
        story.append(Paragraph("美食推荐", styles["H1CN"]))
        story.append(hr())
        for food in data["food_recommendations"]:
            story.append(Paragraph(f"• {food}", styles["BodyCN"]))

    # ---- Budget ----
    if data.get("expenses"):
        story.append(Spacer(1, 16))
        story.append(Paragraph("费用预估", styles["H1CN"]))
        story.append(hr())
        budget = data.get("budget", 0)
        story.append(Paragraph(f"总预算：¥{budget:,}",
                               ParagraphStyle("Budget", fontName=FONT_BOLD, fontSize=12, textColor=COLOR_ACCENT)))
        story.append(Spacer(1, 8))
        story.append(make_expense_table(data["expenses"], styles))

    # ---- Notes ----
    if data.get("notes"):
        story.append(Spacer(1, 16))
        story.append(Paragraph("温馨提示", styles["H1CN"]))
        story.append(hr())
        for note in data["notes"]:
            story.append(Paragraph(f"• {note}", styles["BodyCN"]))

    # ---- Footer ----
    story.append(Spacer(1, 20))
    story.append(hr())
    story.append(Paragraph(f"由 Marvis 旅行规划助手生成 | {datetime.now().strftime('%Y-%m-%d')}",
                           styles["SmallCN"]))

    doc.build(story)
    return output_path


def main():
    if len(sys.argv) < 3:
        print("Usage: generate_travel_pdf.py <input.json> <output.pdf>", file=sys.stderr)
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    result = generate_pdf(data, output_path)
    print(f"PDF generated: {result}")


if __name__ == "__main__":
    main()
