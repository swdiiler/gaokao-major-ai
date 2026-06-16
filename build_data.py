#!/usr/bin/env python3
"""
将 majors_full.json + 评分 + 就业数据 合并为前端可用的精简 JSON
输出: assets/majors_data.json
"""
import json
from pathlib import Path

BASE = Path("/Users/tai/WorkBuddy/2026-06-15-21-07-28/major_analysis")
OUT = Path("/Users/tai/WorkBuddy/2026-06-15-21-07-28/gaokao-site/assets/majors_data.json")

# 读 majors
with (BASE / "majors_full.json").open(encoding="utf-8") as f:
    majors = json.load(f)

# 读 analysis_result
with (BASE / "analysis_result.json").open(encoding="utf-8") as f:
    analysis = json.load(f)

# 兼容 list 或 dict
if isinstance(analysis, dict):
    ai_score = {m["code"]: m for m in analysis.get("majors", [])}
else:
    ai_score = {m["code"]: m for m in analysis}

# 13 学科门类简介
CATEGORIES = {
    "01": {"name": "哲学", "desc": "世界观与方法论,学习如何思考根本性问题。"},
    "02": {"name": "经济学", "desc": "资源配置与市场运行,涵盖金融、贸易、统计等。"},
    "03": {"name": "法学", "desc": "法律规则与社会治理,含政治学、社会学。"},
    "04": {"name": "教育学", "desc": "培养教师与教育研究者,含体育。"},
    "05": {"name": "文学", "desc": "语言文学与艺术创作,含外语、新闻传播。"},
    "06": {"name": "历史学", "desc": "研究人类过去,含考古、文物。"},
    "07": {"name": "理学", "desc": "基础自然科学:数学、物理、化学、生物等。"},
    "08": {"name": "工学", "desc": "工程应用:计算机、电子、机械、土木等(最大门类)。"},
    "09": {"name": "农学", "desc": "农业生产与农业科学。"},
    "10": {"name": "医学", "desc": "临床医学、药学、护理、公共卫生等。"},
    "11": {"name": "军事学", "desc": "军事理论与技术(仅军队院校招生)。"},
    "12": {"name": "管理学", "desc": "工商管理、公共管理、物流等。"},
    "14": {"name": "交叉学科", "desc": "2021 新增,跨学科新兴专业(2026 共 15 个)。"},
}

# 输出精简数据
out = {
    "version": "2026.v1",
    "generated_at": "2026-06-15",
    "year": 2026,
    "total_majors": len(majors),
    "categories": CATEGORIES,
    "majors": [],
}

for m in majors:
    code = m["code"]
    a = ai_score.get(code, {})
    cat_code = code[:2]
    sub_code = code[:4]
    out["majors"].append({
        "code": code,
        "code_suffix": m.get("suffix", ""),
        "name": m["name"],
        "type": m.get("type", ""),
        "category": m.get("category", ""),
        "subcategory": m.get("subcategory", ""),
        "category_code": cat_code,
        "subcategory_code": sub_code,
        "ai_risk": a.get("ai_risk_score", 50),
        "ai_risk_level": a.get("ai_risk_level", "中等"),
        "ai_signals": a.get("ai_signals", []),
        "employment_card": a.get("employment_card", "中性"),
        "ai_summary": a.get("ai_summary", ""),
    })

OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Wrote {len(out['majors'])} majors to {OUT}")
print(f"File size: {OUT.stat().st_size / 1024:.1f} KB")
