# Travel Planning Search Guide

## Search Strategy

When planning a travel itinerary, conduct research in this order:

### Phase 1: Destination Overview
Search for general destination information first:
- `{destination} 旅游攻略 {season/month}`
- `{destination} 必去景点 Top 10`
- `{destination} 最佳旅游季节 {travel_month}`

### Phase 2: Practical Information
Once destination is understood, search for logistics:
- `{destination} 交通攻略 2025`
- `{destination} 住宿推荐 {budget_level}`
- `{destination} 美食必吃榜`
- `{destination} 门票价格 开放时间`

### Phase 3: Deep Dive
For specific needs mentioned by user:
- `{destination} {specific_interest} 推荐` (e.g., "亲子游", "拍照打卡", "小众景点")
- `{destination} {attraction1} to {attraction2} 交通`
- `{destination} 天气 {travel_month}`

### Phase 4: Budget Validation
- `{destination} 人均花费 2025`
- `{origin} 到 {destination} 机票价格`
- `{destination} 酒店价格 {star_level}`

## Output Formatting

After research, compile into structured JSON for PDF generation:

```json
{
    "title": "旅行计划",
    "destination": "...",
    "duration": "...",
    "dates": "...",
    "style": "热门线路",
    "budget": 0,
    "overview": "1-2 paragraph summary...",
    "info": {"出发地": "...", "交通方式": "...", ...},
    "days": [...],
    "expenses": [...],
    "attractions": [...],
    "food_recommendations": [...],
    "notes": [...]
}
```

## Time Allocation Rule of Thumb

- 3-day trip: 2-3 core attractions, moderate pace
- 5-day trip: 4-6 attractions, mix popular + hidden gems
- 7+ day trip: 6-10 attractions, include day trips to nearby areas
- Each day: 2-3 major activities max, leave buffer for meals/transport
