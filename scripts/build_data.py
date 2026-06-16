#!/usr/bin/env python3
"""
scripts/build_data.py
在 GitHub Actions 中运行:
  1) 读 data/majors_full.json + data/analysis_result.json
  2) 生成 assets/majors_data.json + assets/majors_data.csv + Top100 CSVs
"""
import json, csv
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent
ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"
ASSETS_DIR.mkdir(exist_ok=True)

# ---- 读基础数据 ----
with (DATA_DIR / "majors_full.json").open(encoding="utf-8") as f:
    majors = json.load(f)

with (DATA_DIR / "analysis_result.json").open(encoding="utf-8") as f:
    analysis = json.load(f)

analysis_by_code = {m["code"]: m for m in (analysis if isinstance(analysis, list) else analysis.get("majors", []))}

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
    "14": {"name": "交叉学科", "desc": "2021 新增,跨学科新兴专业。"},
}

import datetime
year = datetime.date.today().year

out = {"version": f"{year}.v1", "generated_at": str(datetime.date.today()), "year": year,
       "total_majors": len(majors), "categories": CATEGORIES, "majors": []}

for m in majors:
    code = m["code"]
    a = analysis_by_code.get(code, {})
    out["majors"].append({
        "code": code,
        "code_suffix": m.get("suffix", ""),
        "name": m["name"],
        "type": m.get("type", ""),
        "category": m.get("category", ""),
        "subcategory": m.get("subcategory", ""),
        "category_code": code[:2],
        "subcategory_code": code[:4],
        "ai_risk": a.get("ai_risk_score", 50),
        "ai_risk_level": a.get("ai_risk_tier", a.get("ai_risk_level", "中等")),
        "ai_signals": a.get("ai_signals", []),
        "employment_card": a.get("employment_card", "中性"),
        "ai_summary": a.get("ai_summary", ""),
    })

(ASSETS_DIR / "majors_data.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"JSON: {len(out['majors'])} majors")

# CSV
FIELDS = ["code", "code_suffix", "name", "type", "category", "subcategory",
          "ai_risk", "ai_risk_level", "employment_card", "ai_summary"]
with (ASSETS_DIR / "majors_data.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    for m in out["majors"]:
        w.writerow({k: m.get(k, "") for k in FIELDS})
print("CSV done")

# Top100
def write_top(filename, items):
    TOP_FIELDS = ["排名","专业名","代码","门类","专业类","AI风险分","风险等级","就业状态"]
    with (ASSETS_DIR / filename).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(TOP_FIELDS)
        for i, m in enumerate(items, 1):
            w.writerow([i, m["name"], f'{m["code"]}{m.get("code_suffix","")}',
                        m["category"], m.get("subcategory",""), m["ai_risk"],
                        m["ai_risk_level"], m.get("employment_card","中性")])

write_top("高风险专业Top100.csv", sorted(out["majors"], key=lambda m: m["ai_risk"], reverse=True)[:100])
write_top("低风险专业Top100.csv", sorted(out["majors"], key=lambda m: m["ai_risk"])[:100])
print("Top100 CSVs done")
