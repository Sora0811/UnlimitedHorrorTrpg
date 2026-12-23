/* Unlimited Horror TRPG 規則書入口網站
 *
 * 狀態表示方式（單一策略）：
 *   入口網址  index.html?page=<規則頁面相對路徑>#<頁內錨點>
 *   例：index.html?page=規則/本書說明/簡介/#section2
 * 沒有 page 參數時載入 DEFAULT_PAGE。
 */
(() => {
  'use strict';

  /* ===== 設定 ===== */
  const SITE_TITLE = 'Unlimited Horror TRPG';
  const DEFAULT_PAGE = 'guide/';   // 預設閱讀頁面（相對於 index.html 所在資料夾）
  const PAGE_PARAM = 'page';
  const AI_MIN = 0.2;
  const AI_MAX = 0.4;
  const AI_DEFAULT = 0.25;

  /* ===== 元素 ===== */
  const $ = (sel) => document.querySelector(sel);
  const body = document.body;
  const navFrame = $('#nav-frame');
  const readerFrame = $('#reader-frame');
  const navBtn = $('#nav-toggle');
  const aiBtn = $('#ai-toggle');
  const aiClose = $('#ai-close');
  const contentArea = $('#content-area');
  const resizer = $('#ai-resizer');
  const backdrop = $('#backdrop');
  const notice = $('#notice');
  const searchForm = $('#search-form');
  const searchInput = $('#search-input');
  const searchPanel = $('#search-panel');
  const searchMessage = $('#search-message');

  const desktopMQ = window.matchMedia('(min-width: 1025px)');
  const isDesktop = () => desktopMQ.matches;

  /* 入口網站所在資料夾；GitHub Pages 子路徑（/repo/）也適用 */
  const BASE = new URL('.', location.href);

  /* ===== 路徑工具 ===== */

  /**
   * 相對路徑是否為合法的規則頁面。
   * 現在的條目是「資料夾 + index.html」，網址形如 資源/血統/人類/禍神血脈/
   * 因此同時接受目錄式網址與傳統 .htm 檔名。
   */
  function isValidPage(rel) {
    if (!rel || rel.startsWith('/') || rel.includes('\\')) return false;
    const segs = rel.split('/').filter((s) => s !== '');
    if (segs.length === 0) return false;
    if (segs.some((seg) => seg === '.' || seg === '..')) return false;

    // 目錄式網址：結尾斜線，或整段不含副檔名
    const isDirStyle = rel.endsWith('/') || !/\.[a-z0-9]+$/i.test(rel);
    if (isDirStyle) {
      // 排除入口網站自己
      return !(segs.length === 1 && segs[0] === 'index.html');
    }

    // 檔案式網址（保留舊連結相容）
    if (!/\.html?$/i.test(rel)) return false;
    if (/^index\.html?$/i.test(rel) && segs.length === 1) return false;
    return true;
  }

  /** 絕對 URL → 規則頁面相對路徑（已解碼）；不屬於本站規則頁面則回傳 null */
  function toPage(url) {
    if (url.origin !== BASE.origin || !url.pathname.startsWith(BASE.pathname)) return null;
    let rel;
    try {
      rel = decodeURIComponent(url.pathname.slice(BASE.pathname.length));
    } catch (_) {
      return null;
    }
    // 入口網站本身不是規則頁面
    if (rel === '' || /^index\.html?$/i.test(rel)) return null;
    return isValidPage(rel) ? rel : null;
  }

  /** 規則頁面相對路徑 → 絕對 URL（逐段編碼，中文檔名安全） */
  function pageUrl(page, hash) {
    const url = new URL(page.split('/').map(encodeURIComponent).join('/'), BASE);
    if (hash) url.hash = hash;
    return url.href;
  }

  /** 入口網站自己的網址 */
  function portalUrl(page, hash) {
    const q = '?' + PAGE_PARAM + '=' + page.split('/').map(encodeURIComponent).join('/');
    return location.pathname + q + (hash ? '#' + hash : '');
  }

  /** 由目前網址解析出要顯示的頁面 */
  function readLocation() {
    const p = new URLSearchParams(location.search).get(PAGE_PARAM);
    const hash = location.hash.slice(1);
    if (p && isValidPage(p)) return { page: p, hash };
    return { page: DEFAULT_PAGE, hash: p ? '' : hash };
  }

  /* ===== 訊息列 ===== */

  function showNotice(msg) {
    notice.textContent = msg;
    notice.hidden = false;
  }

  /* ===== 閱讀頁面狀態與歷史紀錄 ===== */

  let cur = readLocation();

  function historyCall(method, state, url) {
    try {
      history[method](state, '', url);
    } catch (_) {
      /* file:// 等環境可能不允許，略過 */
    }
  }

  /** 載入閱讀區。使用 location.replace，避免 iframe 自己多寫一筆瀏覽歷史。 */
  function loadReader(page, hash) {
    const url = pageUrl(page, hash);
    try {
      readerFrame.contentWindow.location.replace(url);
    } catch (_) {
      readerFrame.src = url;
    }
  }

  /** mode: 'push' 新增歷史紀錄；'replace' 取代目前紀錄 */
  function navigate(page, hash, mode) {
    const same = page === cur.page && (hash || '') === (cur.hash || '');
    cur = { page, hash: hash || '' };
    historyCall(same || mode === 'replace' ? 'replaceState' : 'pushState', cur, portalUrl(page, hash));
    loadReader(page, hash);
  }

  window.addEventListener('popstate', () => {
    cur = readLocation();
    loadReader(cur.page, cur.hash);
  });

  /* ===== 頁內錨點 ===== */

  function scrollReaderToHash(hash) {
    try {
      const doc = readerFrame.contentDocument;
      const id = decodeURIComponent(hash);
      const el = doc.getElementById(id) || doc.getElementsByName(id)[0];
      if (el) el.scrollIntoView();
      else if (!id || id.toLowerCase() === 'top') readerFrame.contentWindow.scrollTo(0, 0);
    } catch (_) { /* 略過 */ }
  }

  /* ===== 連結接管（導航 iframe 與閱讀 iframe 共用） ===== */

  const hooked = new WeakSet();

  function onLinkClick(e, source) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;

    const raw = (a.getAttribute('href') || '').trim();
    if (!raw || raw === '#' || /^javascript:/i.test(raw)) return; // 交給原本的 script 處理

    let url;
    try {
      url = new URL(a.href);
    } catch (_) {
      return;
    }
    if (url.protocol !== 'http:' && url.protocol !== 'https:' && url.protocol !== 'file:') return; // mailto: 等

    const page = toPage(url);

    if (page === null) {
      // 外部連結：以新分頁開啟，不載入入口網站的 iframe 裡
      if (url.origin !== BASE.origin && url.protocol !== 'file:') {
        e.preventDefault();
        window.open(url.href, '_blank', 'noopener');
      }
      return; // 本站的圖片、PDF 等非 HTML 檔：維持原行為
    }

    e.preventDefault();
    const hash = url.hash.slice(1);

    if (page === cur.page && hash) {
      // 同頁錨點：只捲動，不重新載入、不新增歷史
      scrollReaderToHash(hash);
      cur = { page, hash };
      historyCall('replaceState', cur, portalUrl(page, hash));
    } else {
      navigate(page, hash, 'push');
    }

    if (source === 'nav' && !isDesktop()) closeOverlays();
  }

  function hookFrame(frame, source) {
    let doc = null;
    try {
      doc = frame.contentDocument;
    } catch (_) { /* 跨來源 */ }

    if (!doc) {
      showNotice(
        location.protocol === 'file:'
          ? '目前以檔案方式開啟，瀏覽器會阻擋入口網站與規則頁面互通。請改用本機伺服器（例如 python -m http.server）或部署到 GitHub Pages。'
          : '無法存取目錄或閱讀區的內容，導航轉送可能無法運作。'
      );
      return null;
    }
    if (!doc.location || doc.location.href === 'about:blank') return null;

    if (!hooked.has(doc)) {
      hooked.add(doc);
      doc.addEventListener('click', (e) => onLinkClick(e, source), true);
    }
    return doc;
  }

  navFrame.addEventListener('load', () => {
    const doc = hookFrame(navFrame, 'nav');
    if (doc && doc.querySelector('frameset')) {
      showNotice('left.htm 是 frameset 結構，入口網站無法接管其中的連結。');
    }
  });

  readerFrame.addEventListener('load', () => {
    const doc = hookFrame(readerFrame, 'reader');
    if (!doc) return;

    let loc;
    try {
      loc = new URL(readerFrame.contentWindow.location.href);
    } catch (_) {
      return;
    }

    const page = toPage(loc);
    if (page) {
      // 若閱讀頁是被規則頁面自己的 script 導向別頁，同步入口網址
      if (page !== cur.page) {
        cur = { page, hash: loc.hash.slice(1) };
        historyCall('pushState', cur, portalUrl(cur.page, cur.hash));
      }
    }

    const t = (doc.title || '').trim();
    document.title = t ? t + ' - ' + SITE_TITLE : SITE_TITLE;
  });

  /* ===== 目錄與 AI 面板開關 ===== */

  function setNav(open) {
    body.dataset.nav = open ? 'open' : 'closed';
    navBtn.setAttribute('aria-expanded', String(open));
  }

  function setAi(open) {
    body.dataset.ai = open ? 'open' : 'closed';
    aiBtn.setAttribute('aria-expanded', String(open));
  }

  function closeOverlays() {
    if (!isDesktop()) {
      setNav(false);
      setAi(false);
    }
  }

  navBtn.addEventListener('click', () => {
    const open = body.dataset.nav !== 'open';
    setNav(open);
    if (open && !isDesktop()) setAi(false);
  });

  aiBtn.addEventListener('click', () => {
    const open = body.dataset.ai !== 'open';
    setAi(open);
    if (open && !isDesktop()) setNav(false);
  });

  aiClose.addEventListener('click', () => setAi(false));
  backdrop.addEventListener('click', closeOverlays);

  desktopMQ.addEventListener('change', () => {
    setNav(isDesktop());      // 桌面預設展開；其他尺寸預設收起
    if (!isDesktop()) setAi(false);
  });

  /* ===== AI 面板寬度調整（桌面） ===== */

  let aiFrac = AI_DEFAULT;

  function setAiFrac(frac) {
    aiFrac = Math.min(AI_MAX, Math.max(AI_MIN, frac));
    contentArea.style.setProperty('--ai-frac', String(aiFrac));
    resizer.setAttribute('aria-valuenow', String(Math.round(aiFrac * 100)));
  }

  resizer.addEventListener('pointerdown', (e) => {
    if (!isDesktop()) return;
    resizer.setPointerCapture(e.pointerId);
    body.classList.add('dragging');
    e.preventDefault();
  });

  resizer.addEventListener('pointermove', (e) => {
    if (!resizer.hasPointerCapture(e.pointerId)) return;
    const rect = contentArea.getBoundingClientRect();
    setAiFrac((rect.right - e.clientX) / rect.width);
  });

  const endDrag = (e) => {
    if (resizer.hasPointerCapture(e.pointerId)) resizer.releasePointerCapture(e.pointerId);
    body.classList.remove('dragging');
  };
  resizer.addEventListener('pointerup', endDrag);
  resizer.addEventListener('pointercancel', endDrag);

  resizer.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') { setAiFrac(aiFrac + 0.01); e.preventDefault(); }
    if (e.key === 'ArrowRight') { setAiFrac(aiFrac - 0.01); e.preventDefault(); }
  });

  /* ===== 搜尋（只有介面，尚未實作） ===== */



  /* ===== 搜尋：新版資料索引 ===== */
  let SEARCH_DATA = null;
  let SEARCH_LOADING = false;

  async function loadSearchIndex() {
    if (SEARCH_DATA) return SEARCH_DATA;
    if (SEARCH_LOADING) return null;
    SEARCH_LOADING = true;
    try {
      const res = await fetch(new URL('search-index.json', BASE));
      SEARCH_DATA = await res.json();
    } catch (_) {
      SEARCH_DATA = [];
    }
    SEARCH_LOADING = false;
    return SEARCH_DATA;
  }

  let ITEM_DATA = null;
  let ITEM_LOADING = false;
  let SEARCH_KIND = '';
  let SEARCH_LAST_Q = '';
  const ACQ_LABEL = { direct: '隨資源特性', tree: '技能樹', upgrade: '提升', attached: '附屬／生成物' };

  async function loadItemIndex() {
    if (ITEM_DATA) return ITEM_DATA;
    if (ITEM_LOADING) return null;
    ITEM_LOADING = true;
    try {
      const res = await fetch(new URL('../data/index/items.json', BASE));
      ITEM_DATA = await res.json();
    } catch (_) {
      ITEM_DATA = [];
    }
    ITEM_LOADING = false;
    return ITEM_DATA;
  }

  function itemMatches(it, q) {
    const ql = q.toLowerCase();
    return (it.name || '').toLowerCase().includes(ql) || (it.summary || '').toLowerCase().includes(ql);
  }

  function renderItemHits(q, items) {
    const wrap = document.createElement('div');
    const kinds = [];
    items.forEach((it) => { if (kinds.indexOf(it.kind) < 0) kinds.push(it.kind); });
    if (items.length) {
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
      Object.keys(groups).forEach((rid) => {
        const g = document.createElement('div');
        g.className = 'item-group';
        const gh = document.createElement('div');
        gh.className = 'item-group-name';
        gh.textContent = rid.replace('title_', '') + '（' + groups[rid].length + '）';
        g.appendChild(gh);
        groups[rid].slice(0, 12).forEach((it) => {
          const a = document.createElement('a');
          a.className = 'item-hit'; a.target = '_blank'; a.rel = 'noopener';
          a.href = 'samples/' + String(it.resource_id || '').replace('/', '__') + '.html';
          const meta = [it.kind, it.level ? 'Lv ' + it.level : '', it.price || '', ACQ_LABEL[it.acquisition] || it.acquisition || ''].filter(Boolean);
          a.innerHTML = '<b>' + mark(it.name || '', q) + '</b>'
            + '<span class="imeta">' + meta.map((x) => '<em>' + mark(String(x), q) + '</em>').join('') + '</span>'
            + (it.prerequisite ? '<span class="ipre">前提：' + mark(String(it.prerequisite), q) + '</span>' : '')
            + (it.summary ? '<span class="isum">' + mark(String(it.summary).slice(0, 90), q) + '</span>' : '');
          g.appendChild(a);
        });
        wrap.appendChild(g);
      });
    }
    return wrap;
  }

  function mark(text, q) {
    const i = text.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return text;
    return text.slice(0, i) + '<mark>' + text.slice(i, i + q.length) + '</mark>' + text.slice(i + q.length);
  }

  function renderSearch(q, hits, card, items) {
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
      ih.textContent = '項目命中（名稱／摘要）';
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
      a.addEventListener('click', (ev) => {
        ev.preventDefault();
        navigate(h.p, '', 'push');
        searchPanel.hidden = true;
      });
      searchPanel.appendChild(a);
    });
  }

  /* ===== 詞條卡（三行） ===== */
  let TERMS = null;
  async function loadTerms() {
    if (TERMS) return TERMS;
    try {
      const res = await fetch(new URL('terms.json', BASE));
      TERMS = await res.json();
    } catch (_) {
      TERMS = [];
    }
    return TERMS;
  }

  function findTerm(q) {
    const m = q.match(/^(.*?)(\d{1,3})$/);
    const base = (m ? m[1] : q).trim();
    const param = m ? m[2] : '';
    if (!base) return null;
    for (const t of TERMS) if (t.term === base) return { t, param };
    for (const t of TERMS) if ((t.aka || []).includes(base)) return { t, param };
    for (const t of TERMS) if (base.length >= 2 && t.term.startsWith(base)) return { t, param: '' };
    return null;
  }

  function termCard(hit, q) {
    if (!hit) return '';
    const t = hit.t;
    const lines = [t.card].concat((t.notes || []).slice(0, 2)).filter(Boolean);
    const aka = (t.aka && t.aka.length) ? `<span class="aka">又稱 ${t.aka.join('、')}</span>` : '';
    const chips = Object.keys(t.param_values || {}).slice(0, 6)
      .map((v) => `<a class="tchip" data-q="${t.term}${v}">${t.term} ${v}</a>`).join('');
    return `<div class="tcard">
      <div class="thead"><b>${mark(t.term, q)}${hit.param ? ' ' + hit.param : ''}</b>${aka}</div>
      ${lines.map((l, i) => `<p class="${i ? 'tnote' : 'tmain'}">${l}</p>`).join('')}
      <div class="tsrc">出處 ${t.source.page}${t.source.p ? ' p' + t.source.p : ''} ｜ ${t.pages || 0} 頁使用</div>
      ${chips ? `<div class="tchips">${chips}</div>` : ''}
    </div>`;
  }

  async function runSearch(raw) {
    const q = (raw || '').trim();
    searchPanel.hidden = false;
    if (!q) { renderSearch('', []); return; }
    const data = await loadSearchIndex();
    if (data === null) { return; }
    const terms = await loadTerms();
    const hit = findTerm(q);
    const itemsAll = await loadItemIndex();
    SEARCH_LAST_Q = q;
    const kindRank = { '附屬': 0, '子資源': 0, '技能': 1, '特性': 2 };
    const itemHits = (itemsAll || []).filter((it) => itemMatches(it, q)).sort((a, b) => {
      const an = ((a.name || '').toLowerCase().includes(q.toLowerCase())) ? 0 : 1;
      const bn = ((b.name || '').toLowerCase().includes(q.toLowerCase())) ? 0 : 1;
      if (an !== bn) return an - bn;
      const ap = (a.prerequisite || '').trim() ? 1 : 0;
      const bp = (b.prerequisite || '').trim() ? 1 : 0;
      if (ap !== bp) return ap - bp;
      const ak = kindRank[a.kind] === undefined ? 9 : kindRank[a.kind];
      const bk = kindRank[b.kind] === undefined ? 9 : kindRank[b.kind];
      return ak - bk;
    });
    const ql = q.toLowerCase();
    const base = hit ? hit.t.term : '';
    const pv = hit ? hit.param : '';
    const hits = data
      .filter((d) => {
        const hay = (d.t + ' ' + d.x).toLowerCase();
        if (pv) {
          // 參數作為子項：只留實際帶「詞 值」的頁面
          return hay.includes((base + pv).toLowerCase())
              || hay.includes((base + ' ' + pv).toLowerCase())
              || hay.includes(('【' + base + pv + '】').toLowerCase());
        }
        return hay.includes(ql) || (hit && hay.includes(base.toLowerCase()));
      })
      .sort((a, b) => (b.t.toLowerCase().includes(ql) ? 1 : 0) - (a.t.toLowerCase().includes(ql) ? 1 : 0));
    renderSearch(q, hits, termCard(hit, q), itemHits);
  }
  searchForm.addEventListener('submit', (e) => {
    e.preventDefault();
    runSearch(searchInput.value);
  });

  searchInput.addEventListener('input', () => {
    if (searchInput.value.trim().length >= 1) runSearch(searchInput.value);
  });

  searchPanel.addEventListener('click', (e) => {
    const chip = e.target.closest('.tchip');
    if (!chip) return;
    e.preventDefault();
    searchInput.value = chip.dataset.q;
    runSearch(chip.dataset.q);
  });

  // 可直接分享的搜尋連結：index.html?q=關鍵字
  const q0 = new URLSearchParams(location.search).get('q');
  if (q0) {
    searchInput.value = q0;
    runSearch(q0);
  }

  document.addEventListener('click', (e) => {
    if (!searchPanel.hidden && !searchForm.contains(e.target)) searchPanel.hidden = true;
  });

  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (!searchPanel.hidden) {
      searchPanel.hidden = true;
    } else {
      closeOverlays();
    }
  });

  /* ===== 初始化 ===== */

  setAiFrac(AI_DEFAULT);
  setNav(isDesktop());
  setAi(false);

  historyCall('replaceState', cur, location.search || location.hash ? portalUrl(cur.page, cur.hash) : location.pathname);
  loadReader(cur.page, cur.hash);

  // 導航 iframe 可能在 script 執行前就已載入完成
  try {
    if (navFrame.contentDocument && navFrame.contentDocument.readyState === 'complete') {
      hookFrame(navFrame, 'nav');
    }
  } catch (_) {
    hookFrame(navFrame, 'nav');
  }
})();
