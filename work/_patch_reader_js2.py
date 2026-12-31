# -*- coding: utf-8 -*-
import io

p = 'reader/script.js'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, label):
    global s
    if s.count(old) != 1:
        raise SystemExit(f'{label}: count={s.count(old)}')
    s = s.replace(old, new)

rep("  let SEARCH_SHOW_ALL = false;\n", "  let SEARCH_SHOW_ALL = false;\n  let SEARCH_SHOW_KINDS = false;\n", 'state')
rep("    if (q !== SEARCH_LAST_Q) { SEARCH_KIND = ''; SEARCH_SHOW_ALL = false; }",
    "    if (q !== SEARCH_LAST_Q) { SEARCH_KIND = ''; SEARCH_SHOW_ALL = false; SEARCH_SHOW_KINDS = false; }", 'reset')

i1 = s.find('  function renderItemHits(q, items) {')
i2 = s.find('  function mark(text, q) {')
assert i1 > 0 and i2 > i1
new_hits = r"""  function escHtml(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function extraSnippet(text, q) {
    const t = String(text || '');
    let i = t.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) {
      const tn = normText(t);
      for (const tk of queryTokens(q)) { const k = tn.indexOf(tk); if (k >= 0) { i = k; break; } }
    }
    if (i < 0) return '';
    const st = Math.max(0, i - 16);
    const en = Math.min(t.length, i + q.length + 40);
    return (st > 0 ? '…' : '') + escHtml(t.slice(st, i)) + '<mark>' + escHtml(t.slice(i, i + q.length)) + '</mark>' + escHtml(t.slice(i + q.length, en)) + '…';
  }
  function renderItemHits(q, items) {
    const wrap = document.createElement('div');
    const kindCount = {};
    items.forEach((it) => { kindCount[it.kind] = (kindCount[it.kind] || 0) + 1; });
    const allKinds = Object.keys(kindCount).sort((a, b) => kindCount[b] - kindCount[a]);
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
    bar.appendChild(mkBtn('', '全部 ' + items.length));
    const visKinds = SEARCH_SHOW_KINDS ? allKinds : allKinds.slice(0, 7);
    visKinds.forEach((k) => bar.appendChild(mkBtn(k, k + ' ' + kindCount[k])));
    if (allKinds.length > 7 && !SEARCH_SHOW_KINDS) {
      const more = document.createElement('button');
      more.type = 'button'; more.className = 'item-chip';
      more.textContent = '+ 其他 ' + (allKinds.length - 7) + ' 類';
      more.addEventListener('click', () => { SEARCH_SHOW_KINDS = true; runSearch(SEARCH_LAST_Q); });
      bar.appendChild(more);
    }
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
      gh.textContent = String(rid || '').replace(/^[a-z]+_/, '').replace(/_/g, ' · ') + '（' + groups[rid].length + '）';
      g.appendChild(gh);
      groups[rid].slice(0, PER_GROUP).forEach((it) => {
        const a = document.createElement('a');
        a.className = 'item-hit'; a.target = '_blank'; a.rel = 'noopener';
        a.href = 'samples/' + String(it.resource_id || '').replace('/', '__') + '.html'
          + (it.anchor ? '#' + it.anchor : '');
        const meta = [it.kind, it.level ? 'Lv ' + it.level : '', it.price || '', ACQ_LABEL[it.acquisition] || it.acquisition || ''].filter(Boolean);
        const ql = q.toLowerCase();
        const inName = (it.name || '').toLowerCase().includes(ql);
        const inSum = (it.summary || '').toLowerCase().includes(ql);
        const snip = (!inName && !inSum && it.extra) ? extraSnippet(it.extra, q) : '';
        a.innerHTML = '<b>' + mark(it.name || '', q) + '</b>'
          + '<span class="imeta">' + meta.map((x) => '<em>' + mark(String(x), q) + '</em>').join('') + '</span>'
          + (it.prerequisite ? '<span class="ipre">前提：' + mark(String(it.prerequisite), q) + '</span>' : '')
          + (it.summary ? '<span class="isum">' + mark(String(it.summary).slice(0, 90), q) + '</span>' : '')
          + (snip ? '<span class="isum">內文：' + snip + '</span>' : '');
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
io.open(p, 'w', encoding='utf-8').write(s)
print('patched2', len(s))
