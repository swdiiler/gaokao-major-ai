#!/usr/bin/env python3
"""
scripts/gen_diff.py
比较本次与上一年数据,生成 diff 报告写到 data/diff_YEAR.md
"""
import json, datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
YEAR = datetime.date.today().year

with (ASSETS / "majors_data.json").open(encoding="utf-8") as f:
    current = json.load(f)

prev_file = DATA / "archive" / f"majors_data_{YEAR-1}.json"
if not prev_file.exists():
    print(f"No previous year data at {prev_file}, skip diff")
    (DATA / f"diff_{YEAR}.md").write_text(
        f"# {YEAR} 年更新 Diff\n\n> 无上一年数据,跳过对比。\n\n"
        f"本年度共 **{current['total_majors']}** 个专业。\n",
        encoding="utf-8"
    )
    exit(0)

with prev_file.open(encoding="utf-8") as f:
    prev = json.load(f)

cur_map = {m["code"]: m for m in current["majors"]}
prev_map = {m["code"]: m for m in prev["majors"]}

added = [cur_map[c] for c in cur_map if c not in prev_map]
removed = [prev_map[c] for c in prev_map if c not in cur_map]
changed_risk = []
for c in set(cur_map) & set(prev_map):
    delta = cur_map[c]["ai_risk"] - prev_map[c]["ai_risk"]
    if abs(delta) >= 5:
        changed_risk.append((cur_map[c]["name"], prev_map[c]["ai_risk"], cur_map[c]["ai_risk"], delta))
changed_risk.sort(key=lambda x: abs(x[3]), reverse=True)

lines = [f"# {YEAR} 年数据更新 Diff\n",
         f"上一年版本:{YEAR-1} · 本年版本:{YEAR}\n"]

lines += [f"\n## 新增专业 ({len(added)} 个)\n"]
for m in added:
    lines.append(f"- `{m['code']}{m.get('code_suffix','')}` {m['name']} ({m['category']})\n")
if not added:
    lines.append("- 无新增专业\n")

lines += [f"\n## 消失专业 ({len(removed)} 个)\n"]
for m in removed:
    lines.append(f"- `{m['code']}` {m['name']}\n")
if not removed:
    lines.append("- 无消失专业\n")

lines += [f"\n## AI 风险分变化 Top10\n",
          "| 专业 | 上一年 | 本年 | 变化 |\n|------|--------|------|------|\n"]
for name, prev_r, cur_r, delta in changed_risk[:10]:
    arrow = "↑" if delta > 0 else "↓"
    lines.append(f"| {name} | {prev_r} | {cur_r} | {arrow}{abs(delta)} |\n")

DATA.mkdir(exist_ok=True)
(DATA / f"diff_{YEAR}.md").write_text("".join(lines), encoding="utf-8")

# 归档本年数据
archive_dir = DATA / "archive"
archive_dir.mkdir(exist_ok=True)
import shutil
shutil.copy(ASSETS / "majors_data.json", archive_dir / f"majors_data_{YEAR}.json")
print(f"Diff written to data/diff_{YEAR}.md, archived to data/archive/majors_data_{YEAR}.json")
