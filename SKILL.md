---
name: travel-planner
description: >
  Comprehensive travel itinerary planner with web research and PDF generation.
  Use when user wants to plan a trip, create a travel itinerary, get destination
  recommendations, or organize a vacation schedule. Triggers on requests like:
  "帮我规划去XX的旅行", "制定一个X天的旅游计划", "推荐XX旅游路线", "plan a trip to X",
  "create a travel itinerary for X", "X日游攻略", "预算X元去XX怎么玩".
  Supports destination research, day-by-day scheduling, budget estimation,
  and outputs a well-formatted PDF file.
---

# Travel Planner

## Workflow

Follow this sequential workflow for every travel planning request:

```
1. Gather Requirements → 2. Research → 3. Plan Itinerary → 4. Generate PDF
```

### Step 1: Gather Requirements

Extract these parameters from user input. Ask only for **missing critical** information (destination, duration). Use defaults for preference parameters:

| Parameter | Required | Default |
|-----------|----------|---------|
| destination | Yes | — |
| duration (days) | Yes | — |
| travel_style | No | "热门线路" |
| budget (total) | No | Estimate based on destination norms |
| origin (departure city) | No | "未指定" |
| dates | No | Current season |
| special_interests | No | None |

**Travel styles**: 热门线路, 深度文化, 美食之旅, 亲子游, 蜜月浪漫, 户外探险, 小众打卡, 休闲度假.

If user specifies a style not in this list, use it as-is.

### Step 2: Research

Use `web_search` and `web_fetch` to gather information. See `references/search_guide.md` for detailed search strategy and query templates.

Research priority order:
1. Must-see attractions and seasonal highlights
2. Transportation logistics (how to get there, city transit)
3. Accommodation options matching budget level
4. Local cuisine and recommended restaurants
5. Practical tips (weather, visa, currency, safety)

**Efficiency rule**: Conduct 3-5 targeted searches max. Focus on synthesizing actionable information, not exhaustive data collection.

### Step 3: Plan Itinerary

Build a structured JSON itinerary document. Follow these rules:

- **Pacing**: 2-3 major activities per day maximum. Include meal breaks, transit time, and rest buffers.
- **Geographic logic**: Group nearby attractions on the same day. Avoid cross-city backtracking.
- **Time allocation reference**: See `references/search_guide.md` for duration-based attraction count guidelines.
- **First day**: Account for arrival and check-in time.
- **Last day**: Leave buffer for departure.

Construct the itinerary as a JSON object matching this schema (write to a temp `.json` file for PDF generation):

```json
{
    "title": "{destination}{duration}日旅行计划",
    "destination": "...",
    "duration": "XdXn",
    "dates": "...",
    "style": "...",
    "budget": 0,
    "overview": "2-3 sentence trip summary, highlighting the overall route and theme",
    "info": {
        "出发地": "...",
        "交通方式": "...",
        "最佳季节": "...",
        "人均预算": "¥..."
    },
    "days": [
        {
            "day": 1,
            "title": "Day theme (e.g., 抵达与城市初探)",
            "theme": "...",
            "schedule": [
                {"time": "09:00-11:00", "activity": "Activity name", "detail": "Details/address/tips"},
                {"time": "12:00-13:30", "activity": "午餐：餐厅名", "detail": "推荐菜品"}
            ],
            "tips": "Practical tip for this day"
        }
    ],
    "expenses": [
        {"category": "交通（往返）", "amount": 0, "note": "预估经济舱/高铁"},
        {"category": "住宿", "amount": 0, "note": "Xd X星级酒店"},
        {"category": "餐饮", "amount": 0, "note": "每日约¥X"},
        {"category": "门票", "amount": 0, "note": "主要景点"},
        {"category": "其他（购物/交通）", "amount": 0, "note": "市内交通+预留"}
    ],
    "attractions": ["景点1 - 一句话亮点", "景点2 - 一句话亮点"],
    "food_recommendations": ["美食1 - 推荐理由", "美食2 - 推荐理由"],
    "notes": [
        "天气与衣着建议",
        "必备物品提醒",
        "安全与文化注意事项"
    ]
}
```

### Step 4: Generate PDF

1. Write the JSON from Step 3 to a temp file: `{temp_dir}/itinerary.json`
2. Ensure `reportlab` is installed (`pip install reportlab` if missing)
3. Run the PDF generation script:

```bash
python {skill_dir}/scripts/generate_travel_pdf.py {temp_dir}/itinerary.json {output_dir}/{filename}.pdf
```

4. The PDF includes: cover page with title/destination, overview, key info table, day-by-day schedule with time slots, food recommendations, expense breakdown table, and travel tips.

### Alternative: Image Output

If user requests image format, generate the same content as a visually formatted Markdown or HTML file, then use `file-agent` to convert to PNG/JPG.

## Resources

### scripts/generate_travel_pdf.py
Python script that converts the itinerary JSON into a professionally formatted A4 PDF with Chinese font support, color-coded sections, tables, and day-by-day layout.

### references/search_guide.md
Detailed web search strategy with phased research approach, query templates, and time allocation rules for different trip durations.
