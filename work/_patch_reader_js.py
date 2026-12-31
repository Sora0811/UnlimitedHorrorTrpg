# -*- coding: utf-8 -*-
import io

p = 'reader/script.js'
s = io.open(p, encoding='utf-8').read()
pairs = io.open('work/_s2t_pairs.txt', encoding='utf-8').read().strip()

def rep(old, new, label):
    global s
    if s.count(old) != 1:
        raise SystemExit(f'{label}: count={s.count(old)}')
    s = s.replace(old, new)

# 1. state + helpers
old = """  let SEARCH_KIND = '';
  let SEARCH_LAST_Q = '';
  const ACQ_LABEL = { direct: '隨資源特性', tree: '技能樹', upgrade: '提升', attached: '附屬／生成物' };
"""
new = """  let SEARCH_KIND = '';
  let SEARCH_LAST_Q = '';
  let SEARCH_SHOW_ALL = false;
  const ACQ_LABEL = { direct: '隨資源特性', tree: '技能樹', upgrade: '提升', attached: '附屬／生成物' };

  // 簡→繁單字對照（zhconv zh-tw；查詢與索引文字做同一個轉換，只供比對）
  const S2T_PAIRS = '__PAIRS__';
  const S2T = {};
  for (let i = 0; i < S2T_PAIRS.length; i += 2) S2T[S2T_PAIRS[i]] = S2T_PAIRS[i + 1];
  const S2T_RE = new RegExp('[' + Object.keys(S2T).join('') + ']');
  function normText(s) {
    s = String(s == null ? '' : s).toLowerCase();
    if (!S2T_RE.test(s)) return s;
    let out = '';
    for (let i = 0; i < s.length; i++) { const ch = s[i]; out += S2T[ch] || ch; }
    return out;
  }
  function queryTokens(q) {
    const t = normText(q).split(/\s+/).filter(Boolean);
    return t.length ? t : [''];
  }
  function itemHay(it) {
    if (it._h === undefined) {
      it._h = normText([it.name || '', it.summary || '', it.extra || '', it.kind || '', it.category || '',
        it.level ? (it.level + '級') : '', it.price || ''].join(' '));
    }
    return it._h;
  }
  function itemMatches(it, q, tks) {
    const hay = itemHay(it);
    const tokens = tks || queryTokens(q);
    return tokens.every((t) => hay.includes(t));
  }
  function pageHay(d) {
    if (d._nh === undefined) d._nh = normText((d.t || '') + ' ' + (d.x || ''));
    return d._nh;
  }
  function pageTitle(d) {
    if (d._nt === undefined) d._nt = normText(d.t || '');
    return d._nt;
  }
  let PAGE_MAP = null;
  let PAGE_MAP_LOADING = false;
  async function loadPageMap() {
    if (PAGE_MAP) return PAGE_MAP;
    if (PAGE_MAP_LOADING) return null;
    PAGE_MAP_LOADING = true;
    try {
      const res = await fetch(new URL('../data/index/page_map.json', BASE));
      PAGE_MAP = await res.json();
    } catch (_) { PAGE_MAP = {}; }
    PAGE_MAP_LOADING = false;
    return PAGE_MAP;
  }
  function samplePageFor(h) {
    if (!PAGE_MAP) return null;
    const k = String(h.p || '').replace(/\\/+$/, '');
    return PAGE_MAP[k] || null;
  }
""".replace('__PAIRS__', pairs)
rep(old, new, 'state')

# 2. old itemMatches -> remove (new version above)
old = """  function itemMatches(it, q) {
    const ql = q.toLowerCase();
    return (it.name || '').toLowerCase().includes(ql) || (it.summary || '').toLowerCase().includes(ql);
  }

"""
rep(old, '', 'old itemMatches')

# 3. renderItemHits
i1 = s.find('  function renderItemHits(q, items) {')
i2 = s.find('  function mark(text, q) {')
assert i1 > 0 and i2 > i1
new_hits = r"""  function renderItemHits(q, items) {
    const wrap = document.createElement('div');
    const kinds = [];
    items.forEach((it) => { if (kinds.indexOf(it.kind) < 0) kinds.push(it.kind); });
    if (!items.length) return wrap;
    const bar = document.createElement('div');
    bar.className = 'item-filter';
    const mkBtn = (k, label) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'item-chip' + (SEARCH_KIND === k ? ' on' : '');
      b.textContent = label;
      b.addEventListener('click', () => { SEARCH_KIND = k; runSearch(SEARCH_LAST_Q); });
      return b;
    };
    bar.appendChild(mkBtn('', '全部'));
    kinds.forEach((k) => bar.appendChild(mkBtn(k, k)));
    wrap.appendChild(bar);
    const shown = items.filter((it) => !SEARCH_KIND || it.kind === SEARCH_KIND);
    const groups = {};
    shown.forEach((it) => { (groups[it.resource_id] = groups[it.resource_id] || []).push(it); });
    const rids = Object.keys(groups);
    const GROUP_LIMIT = 20, PER_GROUP = 8;
    const visRids = SEARCH_SHOW_ALL ? rids : rids.slice(0, GROUP_LIMIT);
    visRids.forEach((rid) => {
      const g = document.createElement('div');
      g.className = 'item-group';
      const gh = document.createElement('div');
      gh.className = 'item-group-name';
      gh.textContent = rid.replace('title_', '') + '（' + groups[rid].length + '）';
      g.appendChild(gh);
      groups[rid].slice(0, PER_GROUP).forEach((it) => {
        const a = document.createElement('a');
        a.className = 'item-hit'; a.target = '_blank'; a.rel = 'noopener';
        a.href = 'samples/' + String(it.resource_id || '').replace('/', '__') + '.html'
          + (it.anchor ? '#' + it.anchor : '');
        const meta = [it.kind, it.level ? 'Lv ' + it.level : '', it.price || '', ACQ_LABEL[it.acquisition] || it.acquisition || ''].filter(Boolean);
        a.innerHTML = '<b>' + mark(it.name || '', q) + '</b>'
          + '<span class="imeta">' + meta.map((x) => '<em>' + mark(String(x), q) + '</em>').join('') + '</span>'
          + (it.prerequisite ? '<span class="ipre">前提：' + mark(String(it.prerequisite), q) + '</span>' : '')
          + (it.summary ? '<span class="isum">' + mark(String(it.summary).slice(0, 90), q) + '</span>' : '');
        g.appendChild(a);
      });
      if (groups[rid].length > PER_GROUP) {
        const more = document.createElement('div');
        more.className = 'item-more';
        more.textContent = '此資源還有 ' + (groups[rid].length - PER_GROUP) + ' 個命中（可切換類型或縮小關鍵字）';
        g.appendChild(more);
      }
      wrap.appendChild(g);
    });
    if (rids.length > GROUP_LIMIT && !SEARCH_SHOW_ALL) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'item-chip item-more-btn';
      btn.textContent = '顯示更多資源群組（還有 ' + (rids.length - GROUP_LIMIT) + ' 組）';
      btn.addEventListener('click', () => { SEARCH_SHOW_ALL = true; runSearch(SEARCH_LAST_Q); });
      wrap.appendChild(btn);
    }
    return wrap;
  }

"""
s = s[:i1] + new_hits + s[i2:]

# 4. renderSearch
i1 = s.find('  function renderSearch(q, hits, card, items) {')
i2 = s.find('  /* ===== 詞條卡（三行） ===== */')
assert i1 > 0 and i2 > i1
new_render = r"""  function renderSearch(q, hits, card, items) {
    searchPanel.innerHTML = card || '';
    items = items || [];
    const head = document.createElement('p');
    head.id = 'search-message';
    head.className = 'tcount';
    head.textContent = q ? ((items.length || hits.length) ? '項目 ' + items.length + ' 個、頁面 ' + hits.length + ' 個（實驗功能）' : '沒有符合的結果') : '搜尋為實驗功能：目前僅做子字串比對，正式版另做篩查與排序';
    searchPanel.appendChild(head);
    if (q && items.length) {
      const ih = document.createElement('p');
      ih.className = 'tcount';
      ih.textContent = '項目命中（名稱／摘要／內文；空格＝多關鍵字）';
      searchPanel.appendChild(ih);
      searchPanel.appendChild(renderItemHits(q, items));
    }
    if (q && hits.length) {
      const ph = document.createElement('p');
      ph.className = 'tcount';
      ph.textContent = '頁面全文命中';
      searchPanel.appendChild(ph);
    }
    hits.slice(0, 30).forEach((h) => {
      const a = document.createElement('a');
      a.className = 'search-hit';
      a.innerHTML = '<b>' + mark(h.t, q) + '</b><span>' + mark(String(h.x).slice(0, 80), q) + '…</span>';
      const sid = samplePageFor(h);
      if (sid) {
        a.href = 'samples/' + String(sid).replace('/', '__') + '.html';
        a.target = '_blank';
        a.rel = 'noopener';
      } else {
        a.addEventListener('click', (ev) => {
          ev.preventDefault();
          navigate(h.p, '', 'push');
          searchPanel.hidden = true;
        });
      }
      searchPanel.appendChild(a);
    });
  }

"""
s = s[:i1] + new_render + s[i2:]

# 5. findTerm
old = """  function findTerm(q) {
    const m = q.match(/^(.*?)(\\d{1,3})$/);
    const base = (m ? m[1] : q).trim();
    const param = m ? m[2] : '';
    if (!base) return null;
    for (const t of TERMS) if (t.term === base) return { t, param };
    for (const t of TERMS) if ((t.aka || []).includes(base)) return { t, param };
    for (const t of TERMS) if (base.length >= 2 && t.term.startsWith(base)) return { t, param: '' };
    return null;
  }
"""
new = """  function findTerm(q) {
    const m = q.match(/^(.*?)(\\d{1,3})$/);
    const base = (m ? m[1] : q).trim();
    const param = m ? m[2] : '';
    if (!base) return null;
    for (const t of TERMS) if (t.term === base) return { t, param, exact: true };
    for (const t of TERMS) if ((t.aka || []).includes(base)) return { t, param, exact: true };
    for (const t of TERMS) if (base.length >= 2 && t.term.startsWith(base)) return { t, param: '', exact: false };
    return null;
  }
"""
rep(old, new, 'findTerm')

# 6. runSearch
i1 = s.find('  async function runSearch(raw) {')
i2 = s.find('  searchForm.addEventListener(\'submit\'')
assert i1 > 0 and i2 > i1
new_run = r"""  async function runSearch(raw) {
    const q = (raw || '').trim();
    searchPanel.hidden = false;
    if (!q) { renderSearch('', []); return; }
    const data = await loadSearchIndex();
    if (data === null) { return; }
    const terms = await loadTerms();
    const pageMap = await loadPageMap();
    const hit = findTerm(q);
    const itemsAll = await loadItemIndex();
    if (q !== SEARCH_LAST_Q) { SEARCH_KIND = ''; SEARCH_SHOW_ALL = false; }
    SEARCH_LAST_Q = q;
    const tks = queryTokens(q);
    const itemHits = (itemsAll || []).filter((it) => itemMatches(it, q, tks)).sort((a, b) => {
      const nq = normText(q);
      const an = normText(a.name || '').includes(nq) ? 0 : 1;
      const bn = normText(b.name || '').includes(nq) ? 0 : 1;
      if (an !== bn) return an - bn;
      const ap = (a.prerequisite || '').trim() ? 1 : 0;
      const bp = (b.prerequisite || '').trim() ? 1 : 0;
      if (ap !== bp) return ap - bp;
      const kindRank = { '附屬': 0, '子資源': 0, '資源': 1, '技能': 2, '特性': 3, '物品': 4, '專長': 4 };
      const ar = a.kind && a.kind.indexOf('資源·') === 0 ? 1 : (kindRank[a.kind] === undefined ? 9 : kindRank[a.kind]);
      const br = b.kind && b.kind.indexOf('資源·') === 0 ? 1 : (kindRank[b.kind] === undefined ? 9 : kindRank[b.kind]);
      return ar - br;
    });
    const qn = normText(q);
    const base = (hit && hit.exact) ? hit.t.term : '';
    const pv = (hit && hit.exact) ? hit.param : '';
    const hits = data
      .filter((d) => {
        const hay = pageHay(d);
        if (pv) {
          // 參數作為子項：只留實際帶「詞 值」的頁面
          return hay.includes((base + pv).toLowerCase())
              || hay.includes((base + ' ' + pv).toLowerCase())
              || hay.includes(('【' + base + pv + '】').toLowerCase());
        }
        return tks.every((t) => hay.includes(t)) || (base && hay.includes(normText(base)));
      })
      .sort((a, b) => (pageTitle(b).includes(qn) ? 1 : 0) - (pageTitle(a).includes(qn) ? 1 : 0));
    const showTerm = hit && (hit.exact || (!itemHits.length && !hits.length));
    renderSearch(q, hits, showTerm ? termCard(hit, q) : '', itemHits);
  }
"""
s = s[:i1] + new_run + s[i2:]

# 7. debounce input
old = """  searchInput.addEventListener('input', () => {
    if (searchInput.value.trim().length >= 1) runSearch(searchInput.value);
  });
"""
new = """  let SEARCH_TIMER = null;
  searchInput.addEventListener('input', () => {
    clearTimeout(SEARCH_TIMER);
    const v = searchInput.value;
    SEARCH_TIMER = setTimeout(() => {
      if (v.trim().length >= 1) runSearch(v); else runSearch('');
    }, 180);
  });
"""
rep(old, new, 'input debounce')

io.open(p, 'w', encoding='utf-8').write(s)
print('patched', len(s))
