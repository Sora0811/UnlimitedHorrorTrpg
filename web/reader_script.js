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
  let SEARCH_LOADING = null;

  async function loadSearchIndex() {
    if (SEARCH_DATA) return SEARCH_DATA;
    if (!SEARCH_LOADING) {
      SEARCH_LOADING = (async () => {
        try {
          const res = await fetch(new URL('search-index.json', BASE));
          SEARCH_DATA = await res.json();
        } catch (_) {
          SEARCH_DATA = [];
        }
        return SEARCH_DATA;
      })();
    }
    return SEARCH_LOADING;
  }

  let ITEM_DATA = null;
  let ITEM_LOADING = false;
  let SEARCH_KIND = '';
  let SEARCH_LAST_Q = '';
  let SEARCH_RUN = 0;
  let SEARCH_SHOW_ALL = false;
  let SEARCH_SHOW_KINDS = false;
  let SEARCH_OP = '';
  let SEARCH_LEVEL = '';
  let SEARCH_PRICE = '';
  const ROLE_LABEL = { get: '取得', upgrade: '條件提升', restrict: '限制・抵消', mention: '內文提及' };
  const LEVEL_ORDER = ['D', 'C', 'B', 'A', 'AA', 'S'];
  const ACQ_LABEL = { direct: '隨資源特性', tree: '技能樹', upgrade: '提升', attached: '附屬／生成物' };

  // 簡→繁單字對照（zhconv zh-tw；查詢與索引文字做同一個轉換，只供比對）
  const S2T_PAIRS = '万萬与與丑醜专專业業丛叢东東丝絲丢丟两兩严嚴丧喪个個丰豐临臨为為丽麗举舉么麼义義乌烏乐樂乔喬习習乡鄉书書买買乱亂争爭于於亏虧云雲亘亙亚亞产產亩畝亲親亵褻亸嚲亿億仅僅仆僕从從仑侖仓倉仪儀们們价價众眾优優伙夥会會伛傴伞傘伟偉传傳伡俥伣俔伤傷伥倀伦倫伧傖伪偽伫佇体體余餘佣傭佥僉侠俠侣侶侥僥侦偵侧側侨僑侩儈侪儕侬儂侭儘俣俁俦儔俨儼俩倆俪儷俫倈俭儉债債倾傾偬傯偻僂偾僨偿償傤儎傥儻傧儐储儲傩儺僞偽儿兒兑兌兖兗党黨兰蘭关關兴興兹茲养養兽獸冁囅内內冈岡册冊写寫军軍农農冯馮冲衝决決况況冻凍净淨凄悽准準凉涼减減凑湊凛凜几幾凤鳳凫鳧凭憑凯凱凶兇击擊凿鑿刍芻划劃刘劉则則刚剛创創删刪别別刬剗刭剄刹剎刽劊刾㓨刿劌剀剴剂劑剐剮剑劍剥剝剧劇劝勸办辦务務劢勱动動励勵劲勁劳勞势勢勋勳勚勩匀勻匦匭匮匱区區医醫华華协協单單卖賣占佔卢盧卤滷卧臥卫衛却卻卺巹厂廠厅廳历歷厉厲压壓厌厭厍厙厐龎厕廁厘釐厢廂厣厴厦廈厨廚厩廄厮廝县縣叁叄参參叆靉叇靆双雙发發变變叙敘叠疊台臺叶葉号號叹嘆叽嘰吁籲后後吓嚇吕呂吗嗎吣唚吨噸听聽启啟吴吳呐吶呒嘸呓囈呕嘔呖嚦呗唄员員呙咼呛嗆呜嗚咏詠咙嚨咛嚀咝噝咤吒咨諮咸鹹响響哑啞哒噠哓嘵哔嗶哕噦哗譁哙噲哜嚌哝噥哟喲唛嘜唝嗊唠嘮唡啢唢嗩唤喚啓啟啧嘖啬嗇啭囀啮齧啯嘓啰囉啴嘽啸嘯喂餵喫吃喷噴喽嘍喾嚳嗫囁嗳噯嘘噓嘤嚶嘱囑噜嚕嚣囂团團园園囱囪围圍囵圇国國图圖圆圓圣聖圹壙场場坏壞块塊坚堅坛壇坜壢坝壩坞塢坟墳坠墜垄壟垅壠垆壚垒壘垦墾垩堊垫墊垭埡垯墶垱壋垲塏垴堖埘塒埙壎埚堝堑塹堕墮塆壪墙牆壮壯声聲壳殼壶壺壸壼处處备備复復够夠头頭夸誇夹夾夺奪奁奩奂奐奋奮奖獎奥奧妆妝妇婦妈媽妩嫵妪嫗妫媯姗姍姹奼娄婁娅婭娆嬈娇嬌娈孌娱娛娲媧娴嫻婳嫿婴嬰婵嬋婶嬸媪媼媭嬃嫒嬡嫔嬪嫱嬙嫺嫻嬀媯嬷嬤孙孫学學孪孿宁寧宝寶实實宠寵审審宪憲宫宮宽寬宾賓寝寢对對寻尋导導寿壽将將尔爾尘塵尝嘗尧堯尴尷尸屍尽盡层層屃屓屉屜届屆属屬屡屢屦屨屿嶼岁歲岂豈岖嶇岗崗岘峴岚嵐岛島岩巖岭嶺岳嶽岽崬岿巋峃嶨峄嶧峡峽峣嶢峤嶠峥崢峦巒峯峰崂嶗崃崍崄嶮崭嶄嵘嶸嵚嶔嵝嶁巅巔巩鞏巯巰币幣帅帥师師帏幃帐帳帘簾帜幟带帶帧幀帮幫帱幬帻幘帼幗幂冪干幹并並幺么广廣庄莊庆慶庐廬庑廡库庫应應庙廟庞龐废廢庼廎廪廩开開异異弃棄弑弒张張弥彌弪弳弯彎弹彈强強归歸当當录錄彟彠彦彥彨彲彻徹征徵径徑徕徠忆憶忏懺忧憂忾愾怀懷态態怂慫怃憮怄慪怅悵怆愴怜憐总總怼懟怿懌恋戀恒恆恳懇恶惡恸慟恹懨恺愷恻惻恼惱恽惲悦悅悫愨悬懸悭慳悮悞悯憫惊驚惧懼惨慘惩懲惫憊惬愜惭慚惮憚惯慣愠慍愤憤愦憒愿願慑懾慭憖懑懣懒懶懔懍戆戇戋戔戏戲戗戧战戰戬戩戯戱户戶扑撲托託执執扩擴扪捫扫掃扬揚扰擾抚撫抛拋抟摶抠摳抡掄抢搶护護报報担擔拟擬拢攏拣揀拥擁拦攔拧擰拨撥择擇挂掛挚摯挛攣挜掗挝撾挞撻挟挾挠撓挡擋挢撟挣掙挤擠挥揮挦撏捝挩捞撈损損捡撿换換捣搗据據掳擄掴摑掷擲掸撣掺摻掼摜揽攬揾搵揿撳搀攙搁擱搂摟搄揯搅攪携攜摄攝摅攄摆擺摇搖摈擯摊攤撄攖撑撐撵攆撷擷撸擼撺攛擜㩵擞擻擡抬攒攢敌敵敚敓敛斂敩斆数數斋齋斓斕斗鬥斩斬断斷无無旧舊时時旷曠旸暘昙曇昵暱昼晝昽曨显顯晋晉晒曬晓曉晔曄晕暈晖暉暂暫暅𣈶暧曖术術朴樸机機杀殺杂雜权權杠槓条條来來杨楊杩榪杰傑极極构構枞樅枢樞枣棗枥櫪枧梘枨棖枪槍枫楓枭梟枱檯柜櫃柠檸柽檉栀梔栅柵标標栈棧栉櫛栊櫳栋棟栌櫨栎櫟栏欄树樹栖棲栗慄样樣栾欒桠椏桡橈桢楨档檔桤榿桥橋桦樺桧檜桨槳桩樁桪樳梦夢梼檮梾棶梿槤检檢棁梲棂欞棱稜椁槨椝槼椟櫝椠槧椢槶椤欏椫樿椭橢椮槮楼樓榄欖榅榲榇櫬榈櫚榉櫸榝樧槚檟槛檻槟檳槠櫧横橫樯檣樱櫻橥櫫橱櫥橹櫓橼櫞檐簷檩檁欢歡欤歟欧歐歼殲殁歿殇殤残殘殒殞殓殮殚殫殡殯殴毆毁毀毂轂毕畢毙斃毡氈毵毿毶𣯶氇氌气氣氢氫氩氬氲氳汇匯汉漢污汙汤湯汹洶沟溝没沒沣灃沤漚沥瀝沦淪沧滄沨渢沩溈沪滬泄洩泞濘泪淚泶澩泷瀧泸瀘泺濼泻瀉泼潑泽澤泾涇洁潔洒灑洼窪浃浹浅淺浆漿浇澆浈湞浉溮浊濁测測浍澮济濟浏瀏浐滻浑渾浒滸浓濃浔潯浕濜涂塗涌湧涚涗涛濤涝澇涞淶涟漣涠潿涡渦涢溳涣渙涤滌润潤涧澗涨漲涩澀淀澱渊淵渌淥渍漬渎瀆渐漸渑澠渔漁渖瀋渗滲温溫游遊湾灣湿溼溁濚溃潰溅濺溆漵溇漊滗潷滚滾滞滯滟灩滠灄满滿滢瀅滤濾滥濫滦灤滨濱滩灘滪澦漤灠潆瀠潇瀟潋瀲潍濰潙溈潜潛潨潀潴瀦澛瀂澜瀾濑瀨濒瀕灏灝灭滅灯燈灵靈灾災灿燦炀煬炉爐炖燉炜煒炝熗点點炼煉炽熾烁爍烂爛烃烴烛燭烟煙烦煩烧燒烨燁烩燴烫燙烬燼热熱焕煥焖燜焘燾煴熅熏燻爱愛爲為爷爺牀床牍牘牦犛牵牽牺犧犊犢状狀犷獷犸獁犹猶狈狽狝獮狞獰独獨狭狹狮獅狯獪狰猙狱獄狲猻猃獫猎獵猕獼猡玀猪豬猫貓猬蝟献獻獭獺玑璣玙璵玚瑒玛瑪玮瑋环環现現玱瑲玺璽珐琺珑瓏珰璫珲琿琎璡琏璉琐瑣琼瓊瑶瑤瑷璦瑸璸璎瓔瓒瓚瓮甕瓯甌电電画畫畅暢畴疇疖癤疗療疟瘧疠癘疡瘍疬癧疭瘲疮瘡疯瘋疱皰疴痾痈癰痉痙痒癢痖瘂痨癆痪瘓痫癇痳痲痹痺瘅癉瘆瘮瘗瘞瘘瘻瘪癟瘫癱瘾癮瘿癭癞癩癡痴癣癬癫癲皁皂皑皚皱皺皲皸盏盞盐鹽监監盖蓋盗盜盘盤眍瞘眦眥眬矓着著睁睜睐睞睑瞼睾睪瞆瞶瞒瞞瞩矚矫矯矶磯矾礬矿礦砀碭码碼砖磚砗硨砚硯砜碸砺礪砻礱砾礫础礎硁硜硅矽硕碩硖硤硗磽硙磑硚礄确確硵磠硷礆碍礙碛磧碜磣碱鹼礼禮祃禡祎禕祕秘祢禰祯禎祷禱祸禍禀稟禄祿禅禪离離秃禿秆稈种種积積称稱秽穢秾穠稆穭税稅稣穌稳穩穑穡穞穭穷窮窃竊窍竅窎窵窑窯窜竄窝窩窥窺窦竇窭窶竈灶竖豎竞競笃篤笋筍笔筆笕筧笺箋笼籠笾籩筑築筚篳筛篩筜簹筝箏筹籌筼篔签籤筿篠简簡箓籙箦簀箧篋箨籜箩籮箪簞箫簫篑簣篓簍篮籃篯籛篱籬簖籪籁籟籴糴类類籼秈粜糶粝糲粤粵粪糞粮糧糁糝糇餱糉粽糍餈紧緊絷縶緼縕縆緪繮韁纔才纟糹纠糾纡紆红紅纣紂纤纖纥紇约約级級纨紈纩纊纪紀纫紉纬緯纭紜纮紘纯純纰紕纱紗纲綱纳納纴紝纵縱纶綸纷紛纸紙纹紋纺紡纻紵纼紖纽紐纾紓线線绀紺绁紲绂紱练練组組绅紳细細织織终終绉縐绊絆绋紼绌絀绍紹绎繹经經绐紿绑綁绒絨结結绔絝绕繞绖絰绗絎绘繪给給绚絢绛絳络絡绝絕绞絞统統绠綆绡綃绢絹绣繡绤綌绥綏绦絛继繼绨綈绩績绪緒绫綾绬緓续續绮綺绯緋绰綽绱鞝绲緄绳繩维維绵綿绶綬绷繃绸綢绹綯绺綹绻綣综綜绽綻绾綰绿綠缀綴缁緇缂緙缃緗缄緘缅緬缆纜缇緹缈緲缉緝缊縕缋繢缌緦缍綞缎緞缏緶缐線缑緱缒縋缓緩缔締缕縷编編缗緡缘緣缙縉缚縛缛縟缜縝缝縫缞縗缟縞缠纏缡縭缢縊缣縑缤繽缥縹缦縵缧縲缨纓缩縮缪繆缫繅缬纈缭繚缮繕缯繒缰韁缱繾缲繰缳繯缴繳缵纘罂罌网網罗羅罚罰罢罷罴羆羁羈羟羥羡羨羣群翘翹翙翽翚翬耢耮耧耬耸聳耻恥聂聶聋聾职職聍聹联聯聩聵聪聰肃肅肠腸肤膚肮骯肴餚肾腎肿腫胀脹胁脅胆膽胜勝胧朧胨腖胪臚胫脛胶膠脉脈脍膾脏髒脐臍脑腦脓膿脔臠脚腳脣唇脱脫脶腡脸臉腊臘腌醃腘膕腭顎腻膩腼靦腽膃腾騰膑臏膻羶臜臢舆輿舣艤舰艦舱艙舻艫艰艱艳豔艺藝节節芈羋芗薌芜蕪芦蘆苁蓯苇葦苈藶苋莧苌萇苍蒼苎薴苏蘇苧薴苹蘋范範茎莖茏蘢茑蔦茔塋茕煢茧繭荆荊荐薦荙薘荚莢荛蕘荜蓽荝萴荞蕎荟薈荠薺荡蕩荣榮荤葷荥滎荦犖荧熒荨蕁荩藎荪蓀荫蔭荬蕒荭葒荮葤药藥莅蒞莱萊莲蓮莳蒔莴萵莶薟获獲莸蕕莹瑩莺鶯莼蓴萚蘀萝蘿萤螢营營萦縈萧蕭萨薩葱蔥蒀蒕蒇蕆蒉蕢蒋蔣蒌蔞蒏醟蓝藍蓟薊蓠蘺蓣蕷蓥鎣蓦驀蔂虆蔘參蔷薔蔹蘞蔺藺蔼藹蔿蒍蕰薀蕲蘄蕴蘊薮藪藓蘚藴蘊蘖櫱虏虜虑慮虚虛虫蟲虬虯虮蟣虱蝨虽雖虾蝦虿蠆蚀蝕蚁蟻蚂螞蚃蠁蚕蠶蚝蠔蚬蜆蛊蠱蛎蠣蛏蟶蛮蠻蛰蟄蛱蛺蛲蟯蛳螄蛴蠐蜕蛻蜗蝸蜡蠟蝇蠅蝈蟈蝉蟬蝎蠍蝼螻蝾蠑螀螿螨蟎蟏蠨衅釁衆眾衔銜补補衬襯衮袞袄襖袅嫋袆褘袜襪袭襲袯襏装裝裆襠裈褌裏裡裢褳裣襝裤褲裥襉褛褸褴襤襕襴覈核见見观觀觃覎规規觅覓视視觇覘览覽觉覺觊覬觋覡觌覿觍覥觎覦觏覯觐覲觑覷觞觴触觸觯觶訚誾詟讋誉譽誊謄讠訁计計订訂讣訃认認讥譏讦訐讧訌讨討让讓讪訕讫訖讬託训訓议議讯訊记記讱訒讲講讳諱讴謳讵詎讶訝讷訥许許讹訛论論讻訩讼訟讽諷设設访訪诀訣证證诂詁诃訶评評诅詛识識诇詗诈詐诉訴诊診诋詆诌謅词詞诎詘诏詔诐詖译譯诒詒诓誆诔誄试試诖詿诗詩诘詰诙詼诚誠诛誅诜詵话話诞誕诟詬诠詮诡詭询詢诣詣诤諍该該详詳诧詫诨諢诩詡诪譸诫誡诬誣语語诮誚误誤诰誥诱誘诲誨诳誑说說诵誦诶誒请請诸諸诹諏诺諾读讀诼諑诽誹课課诿諉谀諛谁誰谂諗调調谄諂谅諒谆諄谇誶谈談谉讅谊誼谋謀谌諶谍諜谎謊谏諫谐諧谑謔谒謁谓謂谔諤谕諭谖諼谗讒谘諮谙諳谚諺谛諦谜謎谝諞谞諝谟謨谠讜谡謖谢謝谣謠谤謗谥諡谦謙谧謐谨謹谩謾谪謫谫譾谬謬谭譚谮譖谯譙谰讕谱譜谲譎谳讞谴譴谵譫谶讖豮豶贝貝贞貞负負贠貟贡貢财財责責贤賢败敗账帳货貨质質贩販贪貪贫貧贬貶购購贮貯贯貫贰貳贱賤贲賁贳貰贴貼贵貴贶貺贷貸贸貿费費贺賀贻貽贼賊贽贄贾賈贿賄赀貲赁賃赂賂赃贓资資赅賅赆贐赇賕赈賑赉賚赊賒赋賦赌賭赍齎赎贖赏賞赐賜赑贔赒賙赓賡赔賠赕賧赖賴赗賵赘贅赙賻赚賺赛賽赜賾赝贗赞贊赟贇赠贈赡贍赢贏赣贛赪赬赵趙赶趕趋趨趱趲趸躉跃躍跄蹌跖蹠跞躒践踐跶躂跷蹺跸蹕跹躚跻躋踊踴踌躊踪蹤踬躓踯躑蹑躡蹒蹣蹰躕蹿躥躏躪躜躦躯軀輼轀车車轧軋轨軌轩軒轪軑轫軔转轉轭軛轮輪软軟轰轟轱軲轲軻轳轤轴軸轵軹轶軼轷軤轸軫轹轢轺軺轻輕轼軾载載轾輊轿轎辀輈辁輇辂輅较較辄輒辅輔辆輛辇輦辈輩辉輝辊輥辋輞辌輬辍輟辎輜辏輳辐輻辑輯辒轀输輸辔轡辕轅辖轄辗輾辘轆辙轍辚轔辞辭辟闢辩辯辫辮边邊辽遼达達迁遷过過迈邁运運还還这這进進远遠违違连連迟遲迩邇迳逕迹跡适適选選逊遜递遞逦邐逻邏遗遺遥遙邓鄧邝鄺邬鄔邮郵邹鄒邺鄴邻鄰郁鬱郏郟郐鄶郑鄭郓鄆郦酈郧鄖郸鄲酂酇酝醞酦醱酰醯酱醬酽釅酾釃酿釀醖醞采採释釋里裡鈎鉤鉢缽鉴鑑銮鑾錾鏨鍼針钅釒钆釓钇釔针針钉釘钊釗钋釙钌釕钍釷钎釺钏釧钐釤钑鈒钒釩钓釣钔鍆钕釹钖鍚钗釵钘鈃钙鈣钚鈽钛鈦钜鉅钝鈍钞鈔钟鍾钠鈉钡鋇钢鋼钣鈑钤鈐钥鑰钦欽钧鈞钨鎢钩鉤钪鈧钫鍅钬鈥钭鈄钮鈕钯鈀钰鈺钱錢钲鉦钳鉗钴鈷钵缽钶鈳钷鉕钸鈽钹鈸钺鉞钻鑽钼鉬钽鉭钾鉀钿鈿铀鈾铁鐵铂鉑铃鈴铄鑠铅鉛铆鉚铇鉋铈鈰铉鉉铊鉈铋鉍铌鈮铍鈹铎鐸铏鉶铐銬铑銠铒鉺铓鋩铔錏铕銪铖鋮铗鋏铘鋣铙鐃铚銍铛鐺铜銅铝鋁铞銱铟銦铠鎧铡鍘铢銖铣銑铤鋌铥銩铦銛铧鏵铨銓铩鎩铪鉿铫銚铬鉻铭銘铮錚铯銫铰鉸铱銥铲鏟铳銃铴鐋铵銨银銀铷銣铸鑄铹鐒铺鋪铻鋙铼錸铽鋱链鏈铿鏗销銷锁鎖锂鋰锃鋥锄鋤锅鍋锆鋯锇鋨锈鏽锉銼锊鋝锋鋒锌鋅锍鋶锎鉲锏鐧锐銳锑銻锒鋃锓鋟锔鋦锕錒锖錆锗鍺锘鍩错錯锚錨锛錛锜錡锝鎝锞錁锟錕锠錩锡錫锢錮锣鑼锤錘锥錐锦錦锧鑕锨鍁锩錈锪鍃锫鉳锬錟锭錠键鍵锯鋸锰錳锱錙锲鍥锳鍈锴鍇锵鏘锶鍶锷鍔锸鍤锹鍬锺鍾锻鍛锼鎪锽鍠锾鍰锿鑀镀鍍镁鎂镂鏤镃鎡镄鐨镅鋂镆鏌镇鎮镈鎛镉鎘镊鑷镋钂镌鐫镍鎳镎錼镏鎦镐鎬镑鎊镒鎰镓鎵镔鑌镕鎔镖鏢镗鏜镘鏝镙鏍镚鏰镛鏞镜鏡镝鏑镞鏃镟鏇镠鏐镡鐔镢钁镣鐐镤鏷镥鑥镦鐓镧鑭镨鐠镩鑹镪鏹镫鐙镬鑊镭鐳镮鐶镯鐲镰鐮镱鐿镲鑔镳鑣镴鑞镵鑱镶鑲长長门門闩閂闪閃闫閆闬閈闭閉问問闯闖闰閏闱闈闲閒闳閎间間闵閔闶閌闷悶闸閘闹鬧闺閨闻聞闼闥闽閩闾閭闿闓阀閥阁閣阂閡阃閫阄鬮阅閱阆閬阇闍阈閾阉閹阊閶阋鬩阌閿阍閽阎閻阏閼阐闡阑闌阒闃阓闠阔闊阕闋阖闔阗闐阘闒阙闕阚闞阛闤队隊阳陽阴陰阵陣阶階际際陆陸陇隴陈陳陉陘陕陝陦隯陧隉陨隕险險随隨隐隱隶隸隽雋难難雇僱雏雛雠讎雳靂雾霧霁霽霉黴霡霢霭靄靓靚靔靝静靜靥靨鞑韃鞒鞽鞯韉鞲韝韦韋韧韌韨韍韩韓韪韙韫韞韬韜韵韻页頁顶頂顷頃顸頇项項顺順须須顼頊顽頑顾顧顿頓颀頎颁頒颂頌颃頏预預颅顱领領颇頗颈頸颉頡颊頰颋頲颌頜颍潁颎熲颏頦颐頤频頻颒頮颓頹颔頷颕頴颖穎颗顆题題颙顒颚顎颛顓颜顏额額颞顳颟顢颠顛颡顙颢顥颣纇颤顫颥顬颦顰颧顴风風飏颺飐颭飑颮飒颯飓颶飔颸飕颼飖颻飗飀飘飄飙飆飚飈飞飛飨饗餍饜饣飠饤飣饥飢饦飥饧餳饨飩饩餼饪飪饫飫饬飭饭飯饮飲饯餞饰飾饱飽饲飼饳飿饴飴饵餌饶饒饷餉饸餄饹餎饺餃饻餏饼餅饽餑饾餖饿餓馀餘馁餒馂餕馃餜馄餛馅餡馆館馇餷馈饋馉餶馊餿馋饞馌饁馍饃馎餺馏餾馐饈馑饉馒饅馓饊馔饌馕饢马馬驭馭驮馱驯馴驰馳驱驅驲馹驳駁驴驢驵駔驶駛驷駟驸駙驹駒驺騶驻駐驼駝驽駑驾駕驿驛骀駘骁驍骂罵骃駰骄驕骅驊骆駱骇駭骈駢骉驫骊驪骋騁验驗骍騂骎駸骏駿骐騏骑騎骒騍骓騅骔騌骕驌骖驂骗騙骘騭骙騤骚騷骛騖骜驁骝騮骞騫骟騸骠驃骡騾骢驄骣驏骤驟骥驥骦驦骧驤髅髏髋髖髌髕鬓鬢鬶鬹魇魘魉魎鮎鯰鱼魚鱽魛鱾魢鱿魷鲀魨鲁魯鲂魴鲃䰾鲄魺鲅鮁鲆鮃鲇鯰鲈鱸鲉鮋鲊鮓鲋鮒鲌鮊鲍鮑鲎鱟鲏鮍鲐鮐鲑鮭鲒鮚鲓鮳鲔鮪鲕鮞鲖鮦鲗鰂鲘鮜鲙鱠鲚鱭鲛鮫鲜鮮鲝鮺鲞鯗鲟鱘鲠鯁鲡鱺鲢鰱鲣鰹鲤鯉鲥鰣鲦鰷鲧鯀鲨鯊鲩鯇鲪鮶鲫鯽鲬鯒鲭鯖鲮鯪鲯鯕鲰鯫鲱鯡鲲鯤鲳鯧鲴鯝鲵鯢鲶鯰鲷鯛鲸鯨鲹鰺鲺鯴鲻鯔鲼鱝鲽鰈鲾鰏鲿鱨鳀鯷鳁鰮鳂鰃鳃鰓鳄鱷鳅鰍鳆鰒鳇鰉鳈鰁鳉鱂鳊鯿鳋鰠鳌鰲鳍鰭鳎鰨鳏鰥鳐鰩鳑鰟鳒鰜鳓鰳鳔鰾鳕鱈鳖鱉鳗鰻鳘鰵鳙鱅鳚䲁鳛鰼鳜鱖鳝鱔鳞鱗鳟鱒鳠鱯鳡鱤鳢鱧鳣鱣鳤䲘鸟鳥鸠鳩鸡雞鸢鳶鸣鳴鸤鳲鸥鷗鸦鴉鸧鶬鸨鴇鸩鴆鸪鴣鸫鶇鸬鸕鸭鴨鸮鴞鸯鴦鸰鴒鸱鴟鸲鴝鸳鴛鸴鷽鸵鴕鸶鷥鸷鷙鸸鴯鸹鴰鸺鵂鸻鴴鸼鵃鸽鴿鸾鸞鸿鴻鹀鵐鹁鵓鹂鸝鹃鵑鹄鵠鹅鵝鹆鵒鹇鷳鹈鵜鹉鵡鹊鵲鹋鶓鹌鵪鹍鵾鹎鵯鹏鵬鹐鵮鹑鶉鹒鶊鹓鵷鹔鷫鹕鶘鹖鶡鹗鶚鹘鶻鹙鶖鹚鷀鹛鶥鹜鶩鹝鷊鹞鷂鹟鶲鹠鶹鹡鶺鹢鷁鹣鶼鹤鶴鹥鷖鹦鸚鹧鷓鹨鷚鹩鷯鹪鷦鹫鷲鹬鷸鹭鷺鹮䴉鹯鸇鹰鷹鹱鸌鹲鸏鹳鸛鹴鸘鹾鹺麦麥麪麵麸麩麹麴麺麵麽麼黄黃黉黌黡黶黩黷黪黲黾黽鼋黿鼌鼂鼍鼉鼗鞀鼹鼴齐齊齑齏齶顎齿齒龀齔龁齕龂齗龃齟龄齡龅齙龆齠龇齜龈齦龉齬龊齪龋齲龌齷龙龍龚龔龛龕龟龜鿎䃮鿏䥑鿒鿓鿔鎶鿭鉨';
  const S2T_CHARS = Array.from(S2T_PAIRS);
  const S2T = {};
  for (let i = 0; i < S2T_CHARS.length; i += 2) S2T[S2T_CHARS[i]] = S2T_CHARS[i + 1];
  const S2T_RE = new RegExp('[' + Object.keys(S2T).join('') + ']', 'u');
  function normText(s) {
    s = String(s == null ? '' : s).toLowerCase();
    if (!S2T_RE.test(s)) return s;
    let out = '';
    for (const ch of s) out += S2T[ch] || ch;
    return out;
  }
  function queryTokens(q) {
    const t = normText(q).split(/\s+/).filter(Boolean);
    return t.length ? t : [''];
  }
  function itemHay(it) {
    if (it._h === undefined) {
      it._h = normText([it.name || '', it.summary || '', it.extra || '', it.kind || '', it.category || '',
        it.level ? (it.level + '級') : '', it.price || '', it.prerequisite || '',
        (it.flags || []).join(' ')].join(' '));
    }
    return it._h;
  }
  function isMetaToken(t) {
    if (/^(aa|s|a|b|c|d|dd|cc|bb|cd|bc|ab)級$/.test(t)) return true;
    if (/^(aa|s|a|b|c|d)\+?\d*$/.test(t)) return true;
    return ['血統','改造','稱號','物品','技能','特性','專長','技藝','瞳術','修真','魔導書','能量池','子資源','附屬'].indexOf(t) >= 0;
  }
  function hitRole(it, q) {
    const tks = queryTokens(q).filter(function (t) { return t && !isMetaToken(t); });
    if (!tks.length) return '';
    const content = [it.name || '', it.summary || '', it.extra || '', it.prerequisite || ''].join('\n');
    const cn = normText(content);
    const REST = /失效|無效|不能|無法|不可|失去|取消|移除|免疫|壓制|阻止|禁止|抑制|抵消|抵抗|豁免|無視|不再/;
    const UP = /提升|增加|再獲得|再增加|加成|強化/;
    const COND = /若|如果|已有|擁有|當你|每次|同時|只要/;
    const GET = /獲得|得到|賦予|提供|給予|使你|使目標|受.*影響/;
    let role = '';
    const rank = { '': 0, mention: 0, get: 1, upgrade: 2, restrict: 3 };
    for (const tk of tks) {
      if (!tk) continue;
      let idx = 0;
      const limit = 40;
      let n = 0;
      while ((idx = cn.indexOf(tk, idx)) >= 0 && n < limit) {
        n++;
        const before = cn.slice(0, idx);
        const mStart = Math.max(before.lastIndexOf('。'), before.lastIndexOf('！'), before.lastIndexOf('？'), before.lastIndexOf('!'), before.lastIndexOf('?'), before.lastIndexOf('；'), before.lastIndexOf(';'), before.lastIndexOf('\n'));
        const afterIdx = idx + tk.length;
        let mEnd = -1;
        for (const ch of ['。', '！', '？', '!', '?', '；', ';', '\n']) {
          const p2 = cn.indexOf(ch, afterIdx);
          if (p2 >= 0 && (mEnd < 0 || p2 < mEnd)) mEnd = p2;
        }
        const ctx = cn.slice(mStart + 1, mEnd < 0 ? cn.length : mEnd + 1);
        let r = '';
        if (REST.test(ctx)) r = 'restrict';
        else if (UP.test(ctx) && COND.test(ctx)) r = 'upgrade';
        else if (GET.test(ctx)) r = 'get';
        if (rank[r] > rank[role]) role = r;
        if (role === 'restrict') break;
        idx += tk.length || 1;
      }
      if (role === 'restrict') break;
    }
    if (!role) {
      const nm = normText(it.name || '');
      if (tks.some(function (tk) { return tk && (nm === tk || nm.replace(/[（(].*$/, '') === tk); })) role = 'get';
    }
    return role || 'mention';
  }
  function priceTier(it) {
    const p = String(it.price || '').trim();
    if (!p) return '—';
    const m = p.match(/(AA|S|A|B|C|D)/i);
    if (!m) return '其他';
    return m[1].toUpperCase();
  }
  function priceOrder(it) {
    const p = String(it.price || '');
    const m = p.match(/(AA|S|A|B|C|D)\s*\+?\s*(\d+)?/i);
    if (!m) return 999999;
    const base = { D: 600, DD: 600, C: 1200, B: 3600, A: 7200, AA: 10800, S: 14400 };
    const t = m[1].toUpperCase();
    return (base[t] || 0) + (m[2] ? parseInt(m[2], 10) : 0);
  }
  function levelRank(lv) {
    const s = lv == null ? '' : String(lv);
    const i = LEVEL_ORDER.indexOf(s);
    return i < 0 ? 90 : i;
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
  let PAGE_MAP_LOADING = null;
  async function loadPageMap() {
    if (PAGE_MAP) return PAGE_MAP;
    if (!PAGE_MAP_LOADING) {
      PAGE_MAP_LOADING = (async () => {
        try {
          const res = await fetch(new URL('../data/index/page_map.json', BASE));
          PAGE_MAP = await res.json();
        } catch (_) { PAGE_MAP = {}; }
        return PAGE_MAP;
      })();
    }
    return PAGE_MAP_LOADING;
  }
  function samplePageFor(h) {
    if (!PAGE_MAP) return null;
    const k = String(h.p || '').replace(/\/+$/, '');
    return PAGE_MAP[k] || null;
  }

  async function loadItemIndex() {
    if (ITEM_DATA) return ITEM_DATA;
    if (!ITEM_LOADING) {
      ITEM_LOADING = (async () => {
        try {
          const res = await fetch(new URL('../data/index/items.json', BASE));
          ITEM_DATA = await res.json();
        } catch (_) {
          ITEM_DATA = [];
        }
        return ITEM_DATA;
      })();
    }
    return ITEM_LOADING;
  }

  function escHtml(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function extraSnippet(text, q) {
    const t = String(text || '');
    let i = t.toLowerCase().indexOf(q.toLowerCase());
    let n = q.length;
    if (i < 0) {
      const tn = normText(t);
      for (const tk of queryTokens(q)) { const k = tn.indexOf(tk); if (k >= 0) { i = k; n = tk.length; break; } }
    }
    if (i < 0) return '';
    const st = Math.max(0, i - 16);
    const en = Math.min(t.length, i + n + 40);
    return (st > 0 ? '…' : '') + escHtml(t.slice(st, i)) + '<mark>' + escHtml(t.slice(i, i + n)) + '</mark>' + escHtml(t.slice(i + n, en)) + '…';
  }
  function renderItemHits(q, items) {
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
    items.forEach(function (it) { if (it._role) opCount[it._role] = (opCount[it._role] || 0) + 1; });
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
        const roles = it._role ? ('<em class="irol irol-' + it._role + '">' + ROLE_LABEL[it._role] + '</em>') : '';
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

  function mark(text, q) {
    const t = String(text == null ? '' : text);
    const i = t.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return escHtml(t);
    return escHtml(t.slice(0, i)) + '<mark>' + escHtml(t.slice(i, i + q.length)) + '</mark>' + escHtml(t.slice(i + q.length));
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

  /* ===== 詞條卡（三行） ===== */
  let TERMS = null;
  let TERMS_LOADING = null;
  async function loadTerms() {
    if (TERMS) return TERMS;
    if (!TERMS_LOADING) {
      TERMS_LOADING = (async () => {
        try {
          const res = await fetch(new URL('terms.json', BASE));
          TERMS = await res.json();
        } catch (_) {
          TERMS = [];
        }
        return TERMS;
      })();
    }
    return TERMS_LOADING;
  }

  function findTerm(q) {
    const m = q.match(/^(.*?)(\d{1,3})$/);
    const base = (m ? m[1] : q).trim();
    const param = m ? m[2] : '';
    if (!base) return null;
    for (const t of TERMS) if (t.term === base) return { t, param, exact: true };
    for (const t of TERMS) if ((t.aka || []).includes(base)) return { t, param, exact: true };
    for (const t of TERMS) if (base.length >= 2 && t.term.startsWith(base)) return { t, param: '', exact: false };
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

  let SEARCH_TIMER = null;
  async function runSearch(raw) {
    const q = (raw || '').trim();
    const run = ++SEARCH_RUN;
    searchPanel.hidden = false;
    if (!q) { renderSearch('', []); return; }
    const data = await loadSearchIndex();
    await loadTerms();
    await loadPageMap();
    const hit = findTerm(q);
    const itemsAll = await loadItemIndex();
    if (run !== SEARCH_RUN) return;
    if (q !== SEARCH_LAST_Q) { SEARCH_KIND = ''; SEARCH_OP = ''; SEARCH_LEVEL = ''; SEARCH_PRICE = ''; SEARCH_SHOW_ALL = false; SEARCH_SHOW_KINDS = false; }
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
      const kindRank = { '附屬': 0, '子資源': 0, '資源': 1, '血統': 1, '改造': 1, '稱號': 1, '瞳術': 1, '修真': 1, '魔導書': 1, '技藝': 1, '技能': 2, '特性': 3, '物品': 4, '專長': 4 };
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
  searchForm.addEventListener('submit', (e) => {
    e.preventDefault();
    clearTimeout(SEARCH_TIMER);
    runSearch(searchInput.value);
  });

  searchInput.addEventListener('input', () => {
    clearTimeout(SEARCH_TIMER);
    const v = searchInput.value;
    SEARCH_TIMER = setTimeout(() => {
      if (v.trim().length >= 1) runSearch(v); else runSearch('');
    }, 180);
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
