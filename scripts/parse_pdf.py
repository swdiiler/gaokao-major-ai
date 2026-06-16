#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Robust parser v4 - handles category code on separate line from name.

Layout pattern:
  02
  学科门类：经济学
  0201 经济学类
  ...
OR
  01 学科门类：哲学   (sometimes combined)
"""
import json
import re
from collections import defaultdict

RAW = '/Users/tai/WorkBuddy/2026-06-15-21-07-28/major_analysis/raw_text.txt'
OUT = '/Users/tai/WorkBuddy/2026-06-15-21-07-28/major_analysis/majors_full.json'

with open(RAW, 'r', encoding='utf-8') as f:
    text = f.read()

text = re.sub(r'\[PAGE_\d+\]', '', text)
text = re.sub(r'—\s*\d+\s*—', '', text)
lines = [l.strip() for l in text.split('\n') if l.strip()]

CATEGORY_FULL_RE = re.compile(r'^(\d{2})\s*学科门类[：:]\s*(.+)$')
CATEGORY_NAME_ONLY_RE = re.compile(r'^学科门类[：:]\s*(.+)$')
SUBCATEGORY_RE = re.compile(r'^(\d{4})\s+(.+类)$')
CODE_BARE_RE = re.compile(r'^(\d{6})([KT]*)$')
CODE_NAME_RE = re.compile(r'^(\d{6})([KT]*?)\s+(\S.*)$')
BARE_CAT_CODE_RE = re.compile(r'^(\d{2})$')
BARE_14_RE = re.compile(r'^14$')

def is_chinese_text(s):
    return bool(re.match(r'^[\u4e00-\u9fa5（）]', s))

def is_parens_tail(s):
    if len(s) > 8:
        return False
    if not re.match(r'^[一-龥（）]+$', s):
        return False
    tail_starts = ('位', '学', '授', '士', '注', '原', '）', ')')
    if any(s.startswith(c) for c in tail_starts):
        return True
    if s in ('）', ')') or re.match(r'^[一-龥]{0,4}[）)]$', s):
        return True
    return False

# Tokenize
tokens = []
i = 0
pending_cat_code = None  # when we see "02" on its own line

while i < len(lines):
    line = lines[i]

    # Cross-disciplinary marker
    if BARE_14_RE.match(line):
        tokens.append({'type': 'category_marker', 'value': '14'})
        i += 1
        continue

    # "01 学科门类：哲学" — full form
    m = CATEGORY_FULL_RE.match(line)
    if m:
        tokens.append({'type': 'category', 'code': m.group(1), 'name': m.group(2).strip()})
        i += 1
        continue

    # "学科门类：经济学" — name-only (code on previous line)
    m = CATEGORY_NAME_ONLY_RE.match(line)
    if m:
        cat_name = m.group(1).strip()
        if pending_cat_code:
            tokens.append({'type': 'category', 'code': pending_cat_code, 'name': cat_name})
            pending_cat_code = None
        else:
            # No code — assign best-guess next 2-digit code
            # We'll fix this in a second pass
            tokens.append({'type': 'category_no_code', 'name': cat_name})
        i += 1
        continue

    # Bare 2-digit code on its own (like "02", "03", "05", "07", "09", "10", "12", "13")
    m = BARE_CAT_CODE_RE.match(line)
    if m:
        # Check if next non-empty line is a category name
        # If so, this is the category code
        # If not, this is something else (probably nothing)
        j = i + 1
        if j < len(lines) and CATEGORY_NAME_ONLY_RE.match(lines[j]):
            pending_cat_code = m.group(1)
            i += 1
            continue
        # Otherwise, not a category code
        i += 1
        continue

    # Subcategory
    m = SUBCATEGORY_RE.match(line)
    if m:
        tokens.append({'type': 'subcategory', 'code': m.group(1), 'name': m.group(2)})
        i += 1
        continue

    # Code+name
    m = CODE_NAME_RE.match(line)
    if m:
        name = m.group(3).strip()
        j = i + 1
        while j < len(lines):
            nl = lines[j]
            if is_parens_tail(nl):
                name = name + nl
                j += 1
            else:
                break
        tokens.append({'type': 'code_name', 'code': m.group(1), 'suffix': m.group(2), 'name': name})
        i = j
        continue

    # Bare code
    m = CODE_BARE_RE.match(line)
    if m and len(line) >= 6 and line[:6].isdigit():
        tokens.append({'type': 'code_bare', 'code': m.group(1), 'suffix': m.group(2)})
        i += 1
        continue

    if is_chinese_text(line):
        name = line
        j = i + 1
        while j < len(lines):
            nl = lines[j]
            if is_parens_tail(nl):
                name = name + nl
                j += 1
            else:
                break
        tokens.append({'type': 'name_only', 'value': name})
        i = j
        continue

    i += 1

# Second pass: assign codes to category_no_code tokens based on their position
# Each category should have a 2-digit code matching the first subcategory's first 2 digits
known_codes = {
    '哲学': '01', '经济学': '02', '法学': '03', '教育学': '04', '文学': '05',
    '历史学': '06', '理学': '07', '工学': '08', '农学': '09', '医学': '10',
    '管理学': '12', '艺术学': '13', '交叉学科': '14',
}
for t in tokens:
    if t['type'] == 'category_no_code':
        nm = t['name']
        t['code'] = known_codes.get(nm, '??')
        t['type'] = 'category'

# Process tokens into majors
current_category = None
current_subcategory = None
majors = []

i = 0
while i < len(tokens):
    t = tokens[i]
    if t['type'] == 'category':
        current_category = f"{t['code']} 学科门类：{t['name']}"
        i += 1
        continue
    if t['type'] == 'category_marker':
        current_category = '14 学科门类：交叉学科'
        i += 1
        continue
    if t['type'] == 'subcategory':
        current_subcategory = f"{t['code']} {t['name']}"
        i += 1
        continue
    if t['type'] == 'code_name':
        majors.append({
            'code': t['code'],
            'suffix': t['suffix'],
            'name': t['name'],
            'category': current_category,
            'subcategory': current_subcategory,
        })
        i += 1
        continue
    if t['type'] == 'code_bare':
        bare_seq = [t]
        j = i + 1
        while j < len(tokens) and tokens[j]['type'] == 'code_bare':
            bare_seq.append(tokens[j])
            j += 1
        name_seq = []
        k = j
        while k < len(tokens) and tokens[k]['type'] == 'name_only':
            name_seq.append(tokens[k]['value'])
            k += 1
        if len(name_seq) >= len(bare_seq):
            for idx, bc in enumerate(bare_seq):
                majors.append({
                    'code': bc['code'],
                    'suffix': bc['suffix'],
                    'name': name_seq[idx],
                    'category': current_category,
                    'subcategory': current_subcategory,
                })
            extra = name_seq[len(bare_seq):]
            if extra and majors:
                majors[-1]['name'] = majors[-1]['name'] + ' ' + ' '.join(extra)
            i = k
        else:
            for idx, bc in enumerate(bare_seq):
                nm = name_seq[idx] if idx < len(name_seq) else f'(未匹配:{bc["code"]})'
                majors.append({
                    'code': bc['code'],
                    'suffix': bc['suffix'],
                    'name': nm,
                    'category': current_category,
                    'subcategory': current_subcategory,
                })
            i = k
        continue
    if t['type'] == 'name_only':
        if majors:
            last = majors[-1]
            if re.search(r'学士$', last['name']) and '学位）' not in last['name']:
                last['name'] = last['name'] + ' ' + t['value']
        i += 1
        continue
    i += 1

# Dedupe
seen = {}
for m in majors:
    seen[m['code']] = m
majors_dedup = list(seen.values())

# Clean
for m in majors_dedup:
    m['name'] = re.sub(r'\s+', ' ', m['name']).strip()

# Type
for m in majors_dedup:
    sfx = m['suffix']
    if sfx == 'K':
        m['type'] = '国家控制布点专业'
    elif sfx == 'T':
        m['type'] = '特设专业'
    elif sfx == 'TK':
        m['type'] = '特设+国家控制布点专业'
    else:
        m['type'] = '基本专业'

# Stats
print(f'Total majors: {len(majors_dedup)}')
no_name = [m for m in majors_dedup if not m['name'] or m['name'].startswith('(未匹配')]
print(f'Without name: {len(no_name)}')

cat_counts = defaultdict(int)
cat_to_names = defaultdict(set)
for m in majors_dedup:
    cat_key = m['category']
    cat_counts[cat_key] += 1
    cat_to_names[cat_key].add(m['subcategory'])

print('\nPer 学科门类:')
for cat, count in sorted(cat_counts.items()):
    n_sub = len(cat_to_names[cat])
    print(f'  {cat}: {count} majors, {n_sub} 专业类')

sub_count = len(set(m['subcategory'] for m in majors_dedup))
print(f'\nTotal unique 专业类: {sub_count}')

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(majors_dedup, f, ensure_ascii=False, indent=2)

print(f'\nSaved {len(majors_dedup)} majors to {OUT}')
