# Travel Planner - Marvis Skill

> 智能旅游路线规划助手，联网搜索 + 自动生成 PDF 旅行计划

## 功能

- 输入目的地、天数、预算、风格 → 自动规划完整行程
- 联网搜索景点、美食、交通、住宿等实时信息
- 按日编排行程（每日 2-3 个核心活动，地理相邻原则）
- 生成 A4 排版 PDF，含费用明细表、美食推荐、实用贴士
- 支持多种旅行风格：热门线路 / 深度文化 / 美食之旅 / 亲子游 / 户外探险 等

## 安装

1. 下载 `travel-planner.skill` 文件
2. 放入 Marvis 的 `skills/custom/` 目录
3. 解压：
   ```bash
   unzip travel-planner.skill -d skills/custom/
   ```
4. 重启 Marvis 会话即可使用

## 使用

直接对 Marvis 说：

- "帮我规划一个成都4天3晚的旅行，预算4000"
- "制定一个东京5日深度文化游"
- "预算3000元，去云南玩一周怎么安排"

## 效果预览

生成的 PDF 包含：
- 封面（目的地 / 天数 / 日期 / 风格）
- 行程概览 + 关键信息表
- 每日详细行程（时间轴 + 活动描述 + Tips）
- 美食推荐清单
- 费用预估明细表
- 出行温馨提示

## 文件结构

```
travel-planner/
├── SKILL.md                         # Skill 主文件（工作流定义）
├── scripts/
│   └── generate_travel_pdf.py       # PDF 生成脚本（reportlab）
└── references/
    └── search_guide.md              # 联网搜索策略指南
```

## 依赖

生成 PDF 需要 `reportlab`，首次使用会自动安装：

```bash
pip install reportlab
```

## 许可

MIT
