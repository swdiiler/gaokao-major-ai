#!/usr/bin/env python3
"""
生成 CSV 导出文件
"""
import json, csv
from pathlib import Path

ASSETS = Path("/Users/tai/WorkBuddy/2026-06-15-21-07-28/gaokao-site/assets")
with (ASSETS / "majors_data.json").open(encoding="utf-8") as f:
    data = json.load(f)

majors = data["majors"]

FIELDS = ["code", "code_suffix", "name", "type", "category", "subcategory",
          "ai_risk", "ai_risk_level", "employment_card", "ai_summary"]

# 全量 CSV
with (ASSETS / "majors_data.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    for m in majors:
        row = {k: m.get(k, "") for k in FIELDS}
        row["ai_summary"] = row.get("ai_summary", "")
        w.writerow(row)
print(f"全量 CSV: {(ASSETS / 'majors_data.csv').stat().st_size // 1024} KB")

TOP_FIELDS = ["排名", "专业名", "代码", "门类", "专业类", "AI风险分", "风险等级", "就业状态"]

# 高风险 Top100
top_risk = sorted(majors, key=lambda m: m["ai_risk"], reverse=True)[:100]
with (ASSETS / "高风险专业Top100.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(TOP_FIELDS)
    for i, m in enumerate(top_risk, 1):
        w.writerow([i, m["name"], f'{m["code"]}{m.get("code_suffix","")}',
                    m["category"], m.get("subcategory", ""),
                    m["ai_risk"], m["ai_risk_level"], m.get("employment_card", "中性")])
print(f"高风险 Top100 CSV done")

# 低风险 Top100
top_safe = sorted(majors, key=lambda m: m["ai_risk"])[:100]
with (ASSETS / "低风险专业Top100.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(TOP_FIELDS)
    for i, m in enumerate(top_safe, 1):
        w.writerow([i, m["name"], f'{m["code"]}{m.get("code_suffix","")}',
                    m["category"], m.get("subcategory", ""),
                    m["ai_risk"], m["ai_risk_level"], m.get("employment_card", "中性")])
print(f"低风险 Top100 CSV done")
