// 高考专业数据 - 通用工具与渲染函数

const STATE = {
  data: null,
  filtered: [],
  sortKey: 'ai_risk',
  sortDir: 'desc',
  filter: { q: '', category: 'all', level: 'all', card: 'all' },
};

// 加载数据
async function loadData() {
  try {
    const res = await fetch('assets/majors_data.json?v=2026v1');
    STATE.data = await res.json();
    STATE.filtered = [...STATE.data.majors];
    return STATE.data;
  } catch (e) {
    console.error('数据加载失败', e);
    document.body.insertAdjacentHTML('afterbegin',
      '<div class="callout danger" style="margin:20px;border-radius:8px;">数据加载失败。请通过 <code>python -m http.server</code> 启动本地预览(直接打开 file:// 会因浏览器同源策略无法读取 JSON)。</div>'
    );
  }
}

// 风险等级
function riskLevel(score) {
  if (score >= 70) return { cls: 'high', label: '高', color: 'high' };
  if (score >= 40) return { cls: 'mid', label: '中', color: 'mid' };
  return { cls: 'low', label: '低', color: 'low' };
}

function cardClass(card) {
  if (!card) return 'gray';
  if (card.includes('红')) return 'red';
  if (card.includes('黄')) return 'yellow';
  if (card.includes('绿')) return 'green';
  return 'gray';
}

// 渲染风险条
function riskBarHTML(score) {
  const lvl = riskLevel(score);
  return `
    <div class="risk-bar">
      <div class="risk-bar-track">
        <div class="risk-bar-fill ${lvl.cls}" style="width:${score}%"></div>
      </div>
      <span class="risk-bar-num ${lvl.cls}">${score}</span>
    </div>
  `;
}

// 渲染单个专业行(可重用)
function majorRowHTML(m, showSubcat = true) {
  return `
    <tr data-code="${m.code}">
      <td><code style="font-size:11px;color:#6b7280">${m.code}${m.code_suffix || ''}</code></td>
      <td>
        <div class="major-name">${escapeHTML(m.name)}</div>
        ${showSubcat && m.subcategory ? `<div class="major-meta">${escapeHTML(m.subcategory)}</div>` : ''}
      </td>
      <td>${escapeHTML(m.category.split(' ')[0] || m.category)}</td>
      <td>${riskBarHTML(m.ai_risk)}</td>
      <td><span class="badge ${riskLevel(m.ai_risk).cls === 'high' ? 'red' : riskLevel(m.ai_risk).cls === 'mid' ? 'yellow' : 'green'}">${m.ai_risk_level}</span></td>
      <td><span class="badge ${cardClass(m.employment_card)}">${escapeHTML(m.employment_card || '中性')}</span></td>
      <td><a href="majors.html?code=${m.code}" style="color:var(--primary);text-decoration:none;font-size:12px">查看 →</a></td>
    </tr>
  `;
}

function escapeHTML(s) {
  if (s == null) return '';
  return String(s).replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}

// 通用排序
function sortData(key) {
  if (STATE.sortKey === key) {
    STATE.sortDir = STATE.sortDir === 'asc' ? 'desc' : 'asc';
  } else {
    STATE.sortKey = key;
    STATE.sortDir = key === 'ai_risk' ? 'desc' : 'asc';
  }
  STATE.filtered.sort((a, b) => {
    const va = a[key], vb = b[key];
    if (typeof va === 'number') {
      return STATE.sortDir === 'asc' ? va - vb : vb - va;
    }
    const sa = String(va || ''), sb = String(vb || '');
    return STATE.sortDir === 'asc' ? sa.localeCompare(sb, 'zh') : sb.localeCompare(sa, 'zh');
  });
}

// 通用过滤
function applyFilter() {
  const { q, category, level, card } = STATE.filter;
  STATE.filtered = STATE.data.majors.filter(m => {
    if (q) {
      const hay = `${m.code} ${m.name} ${m.subcategory} ${m.category}`.toLowerCase();
      if (!hay.includes(q.toLowerCase())) return false;
    }
    if (category !== 'all' && m.category_code !== category) return false;
    if (level !== 'all') {
      const lvl = m.ai_risk >= 70 ? 'high' : m.ai_risk >= 40 ? 'mid' : 'low';
      if (lvl !== level) return false;
    }
    if (card !== 'all' && (m.employment_card || '中性') !== card) return false;
    return true;
  });
  sortData(STATE.sortKey);
}

// 更新表头排序样式
function updateSortHeaders() {
  document.querySelectorAll('th[data-sort]').forEach(th => {
    th.classList.remove('sorted-asc', 'sorted-desc');
    if (th.dataset.sort === STATE.sortKey) {
      th.classList.add(STATE.sortDir === 'asc' ? 'sorted-asc' : 'sorted-desc');
    }
  });
}

// 渲染主体表格
function renderTable(tbodyId, opts = {}) {
  const tbody = document.getElementById(tbodyId);
  if (!tbody) return;
  const list = opts.useFiltered === false ? STATE.data.majors : STATE.filtered;
  const sliced = opts.limit ? list.slice(0, opts.limit) : list;
  tbody.innerHTML = sliced.map(m => majorRowHTML(m, opts.showSubcat !== false)).join('');
  updateSortHeaders();
}

// 设置表格头部点击
function setupTableSort(tableId, tbodyId) {
  const thead = document.querySelector(`#${tableId} thead`);
  if (!thead) return;
  thead.querySelectorAll('th[data-sort]').forEach(th => {
    th.addEventListener('click', () => {
      sortData(th.dataset.sort);
      renderTable(tbodyId);
    });
  });
}

// 设置过滤控件
function setupFilters(filterIds, tbodyId) {
  filterIds.forEach(({ id, key }) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('input', () => {
      STATE.filter[key] = el.value;
      applyFilter();
      renderTable(tbodyId);
    });
  });
}

// URL 参数获取
function getParam(name) {
  return new URLSearchParams(location.search).get(name);
}
