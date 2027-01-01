# -*- coding: utf-8 -*-
import io

p = 'reader/script.js'
s = io.open(p, encoding='utf-8').read()

i = s.find('  function renderItemHits(q, items) {')
j = s.find('  function mark(text, q) {', i)
assert i >= 0 and j > i, (i, j)

new_fn = r'''  function renderItemHits(q, items) {
    const wrap = document.createElement('div');
    items.forEach(function (it) { it._role = hitRole(it, q); });
    if (!items.length) return wrap;
    const mkChip = function (label, on, fn) {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'item-chip' + (on ? ' on' : '');
      b.textContent = label; b.addEventListener('click', fn); return b;
    };
    // 類型
    const kindCount = {};
    items.forEach(function (it) { kindCount[it.kind] = (kindCount[it.kind] || 0) + 1; });
    const allKinds = Object.keys(kindCount).sort(function (a, b) { return kindCount[b] - kindCount[a]; });
    const bar = document.createElement('div'); bar.className = 'item-filter';
    bar.appendChild(mkChip('全部 ' + items.length, SEARCH_KIND === '', function () { SEARCH_KIND = ''; runSearch(SEARCH_LAST_Q); }));
    const visKinds = SEARCH_SHOW_KINDS ? allKinds : allKinds.slice(0, 7);
    visKinds.forEach(function (k) {
      bar.appendChild(mkChip(k + ' ' + kindCount[k], SEARCH_KIND === k, function () { SEARCH_KIND = (SEARCH_KIND === k ? '' : k); runSearch(SEARCH_LAST_Q); }));
    });
    if (allKinds.length > 7 && !SEARCH_SHOW_KINDS) {
      bar.appendChild(mkChip('+ 其他 ' + (allKinds.length - 7) + ' 類', false, function () { SEARCH_SHOW_KINDS = true; runSearch(SEARCH_LAST_Q); }));
    }
    wrap.appendChild(bar);
    // 級別
    const lvCount = {};
    items.forEach(function (it) { const k = (it.level == null || it.level === '') ? '—' : String(it.level); lvCount[k] = (lvCount[k] || 0) + 1; });
    const lvs = Object.keys(lvCount).sort(function (a, b) { return levelRank(a) - levelRank(b); });
    if (lvs.length > 1) {
      const b2 = document.createElement('div'); b2.className = 'item-filter';
      b2.appendChild(mkChip('級別：全部', SEARCH_LEVEL === '', function () { SEARCH_LEVEL = ''; runSearch(SEARCH_LAST_Q); }));
      lvs.forEach(function (k) {
        b2.appendChild(mkChip((k === '—' ? '無級別' : k) + ' ' + lvCount[k], SEARCH_LEVEL === k, function () { SEARCH_LEVEL = (SEARCH_LEVEL === k ? '' : k); runSearch(SEARCH_LAST_Q); }));
      });
      wrap.appendChild(b2);
    }
    // 價格
    const prCount = {};
    items.forEach(function (it) { const k = priceTier(it); prCount[k] = (prCount[k] || 0) + 1; });
    const prs = Object.keys(prCount).sort(function (a, b) {
      if (a === '—') return 1; if (b === '—') return -1;
      const ia = LEVEL_ORDER.indexOf(a), ib = LEVEL_ORDER.indexOf(b);
      return (ia < 0 ? 90 : ia) - (ib < 0 ? 90 : ib);
    });
    if (prs.length > 1) {
      const b3 = document.createElement('div'); b3.className = 'item-filter';
      b3.appendChild(mkChip('價格：全部', SEARCH_PRICE === '', function () { SEARCH_PRICE = ''; runSearch(SEARCH_LAST_Q); }));
      prs.forEach(function (k) {
        b3.appendChild(mkChip('價格 ' + k + ' ' + prCount[k], SEARCH_PRICE === k, function () { SEARCH_PRICE = (SEARCH_PRICE === k ? '' : k); runSearch(SEARCH_LAST_Q); }));
      });
      wrap.appendChild(b3);
    }
    // 操作（取得／條件提升／限制・抵消／內文提及）
    const opCount = {};
    items.forEach(function (it) { opCount[it._role] = (opCount[it._role] || 0) + 1; });
    const ops = ['get', 'upgrade', 'restrict', 'mention'].filter(function (k) { return opCount[k]; });
    if (ops.length > 1) {
      const b4 = document.createElement('div'); b4.className = 'item-filter';
      b4.appendChild(mkChip('操作：全部', SEARCH_OP === '', function () { SEARCH_OP = ''; runSearch(SEARCH_LAST_Q); }));
      ops.forEach(function (k) {
        b4.appendChild(mkChip(ROLE_LABEL[k] + ' ' + opCount[k], SEARCH_OP === k, function () { SEARCH_OP = (SEARCH_OP === k ? '' : k); runSearch(SEARCH_LAST_Q); }));
      });
      wrap.appendChild(b4);
    }
    const shownAll = items.filter(function (it) {
      if (SEARCH_KIND && it.kind !== SEARCH_KIND) return false;
      if (SEARCH_OP && it._role !== SEARCH_OP) return false;
      if (SEARCH_LEVEL) { const k = (it.level == null || it.level === '') ? '—' : String(it.level); if (k !== SEARCH_LEVEL) return false; }
      if (SEARCH_PRICE && priceTier(it) !== SEARCH_PRICE) return false;
      return true;
    });
    const status = document.createElement('p'); status.className = 'tcount'; status.id = 'item-filter-status';
    status.textContent = '顯示 ' + shownAll.length + ' / ' + items.length + ' 個項目' + (SEARCH_OP ? '（操作：' + ROLE_LABEL[SEARCH_OP] + '）' : '');
    wrap.appendChild(status);
    const shown = shownAll.slice().sort(function (a, b) {
      const ap = (a.prerequisite || '').trim() ? 1 : 0, bp = (b.prerequisite || '').trim() ? 1 : 0;
      if (ap !== bp) return ap - bp;
      const cls = function (x) { if (x.kind === '物品' || x.kind === '附屬' || x.kind === '子資源') return 0; if (x.kind === '技能' || x.kind === '特性') return 1; return 2; };
      const ac = cls(a), bc = cls(b);
      if (ac !== bc) return ac - bc;
      const al = levelRank(a.level), bl = levelRank(b.level);
      if (al !== bl) return al - bl;
      const apr = priceOrder(a), bpr = priceOrder(b);
      if (apr !== bpr) return apr - bpr;
      return String(a.name || '').localeCompare(String(b.name || ''));
    });
    const groups = {};
    shown.forEach(function (it) { (groups[it.resource_id] = groups[it.resource_id] || []).push(it); });
    const rids = Object.keys(groups);
    const GROUP_LIMIT = 20, PER_GROUP = 8;
    const visRids = SEARCH_SHOW_ALL ? rids : rids.slice(0, GROUP_LIMIT);
    visRids.forEach(function (rid) {
      const g = document.createElement('div'); g.className = 'item-group';
      const gh = document.createElement('div'); gh.className = 'item-group-name';
      gh.textContent = String(rid || '').replace(/^[a-z]+_/, '').replace(/_/g, ' · ') + '（' + groups[rid].length + '）';
      g.appendChild(gh);
      groups[rid].slice(0, PER_GROUP).forEach(function (it) {
        const a = document.createElement('a');
        a.className = 'item-hit'; a.target = '_blank'; a.rel = 'noopener';
        a.href = 'samples/' + String(it.resource_id || '').replace('/', '__') + '.html' + (it.anchor ? '#' + it.anchor : '');
        const meta = [it.kind, it.level ? 'Lv ' + it.level : '', it.price || '', ACQ_LABEL[it.acquisition] || it.acquisition || ''].filter(Boolean);
        const ql = q.toLowerCase();
        const inName = (it.name || '').toLowerCase().includes(ql);
        const inSum = (it.summary || '').toLowerCase().includes(ql);
        const snip = (!inName && !inSum && it.extra) ? extraSnippet(it.extra, q) : '';
        const roles = '<em class="irol irol-' + it._role + '">' + ROLE_LABEL[it._role] + '</em>';
        const fl = (it.flags || []).map(function (x) { return '<em class="iflag">' + mark(String(x), q) + '</em>'; }).join('');
        a.innerHTML = '<b>' + mark(it.name || '', q) + '</b>'
          + '<span class="imeta">' + roles + fl + meta.map(function (x) { return '<em>' + mark(String(x), q) + '</em>'; }).join('') + '</span>'
          + (it.prerequisite ? '<span class="ipre">前提：' + mark(String(it.prerequisite), q) + '</span>' : '')
          + (it.summary ? '<span class="isum">' + mark(String(it.summary).slice(0, 90), q) + '</span>' : '')
          + (snip ? '<span class="isum">內文：' + snip + '</span>' : '');
        g.appendChild(a);
      });
      if (groups[rid].length > PER_GROUP) {
        const more = document.createElement('div'); more.className = 'item-more';
        more.textContent = '此資源還有 ' + (groups[rid].length - PER_GROUP) + ' 個命中（可切換類型或縮小關鍵字）';
        g.appendChild(more);
      }
      wrap.appendChild(g);
    });
    if (rids.length > GROUP_LIMIT && !SEARCH_SHOW_ALL) {
      const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'item-chip item-more-btn';
      btn.textContent = '顯示更多資源群組（還有 ' + (rids.length - GROUP_LIMIT) + ' 組）';
      btn.addEventListener('click', function () { SEARCH_SHOW_ALL = true; runSearch(SEARCH_LAST_Q); });
      wrap.appendChild(btn);
    }
    return wrap;
  }

'''
s = s[:i] + new_fn + s[j:]

old_reset = "    if (q !== SEARCH_LAST_Q) { SEARCH_KIND = ''; SEARCH_SHOW_ALL = false; SEARCH_SHOW_KINDS = false; }"
assert s.count(old_reset) == 1
s = s.replace(old_reset, "    if (q !== SEARCH_LAST_Q) { SEARCH_KIND = ''; SEARCH_OP = ''; SEARCH_LEVEL = ''; SEARCH_PRICE = ''; SEARCH_SHOW_ALL = false; SEARCH_SHOW_KINDS = false; }")
io.open(p, 'w', encoding='utf-8').write(s)
print('script.js R3 patched')
