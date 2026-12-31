# -*- coding: utf-8 -*-
"""物品總覽（可切換：原文目錄 / 依等級 / 依類型）。
由 data/wupin/*.json 讀 item cards；輸出 reader/samples/items_overview.html。
"""
import glob
import html
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'reader', 'samples', 'items_overview.html')
LEVELS = ['D', 'C', 'B', 'A', 'S', 'AA', 'SS', '無支線', '未標']


def esc(s):
    return html.escape('' if s is None else str(s))


def parse_level(it):
    lv = it.get('level')
    if lv:
        lv = str(lv).strip()
        if '無支線' in lv:
            return '無支線'
        return lv
    pr = str(it.get('price') or '')
    m = re.match(r'\s*(無支線|AA|SS|DD|CC|BB|[DCSAB])\b', pr)
    if m:
        return m.group(1)
    if '無支線' in pr:
        return '無支線'
    return '未標'


def derive_type(doc, it):
    src = doc.get('source', '')
    path = src.replace('資源/物品/', '')
    name = doc.get('name', '')
    cat = str(it.get('category') or '')
    s = path + ' ' + name + ' ' + cat
    if '消耗品' in s or '彈藥' in s or '藥品' in s or '丹藥' in s or '藥水' in s or '毒藥' in s or '爆炸物' in s or '神油' in s:
        return '消耗品'
    if '載具' in s or '機械類' in s or '生物類戰獸' in s or '無人機' in s or '前進基地' in s:
        return '載具'
    if '防具' in s or '輕甲' in s or '重甲' in s or '盾' in s or '盔甲' in s or '盾牌' in s:
        return '防具'
    if '附魔' in s or '改造' in s:
        return '附魔／改造'
    if '劇情物品' in s:
        return '劇情物品'
    if '武器' in s or '手槍' in s or '步槍' in s or '機槍' in s or '炮' in s or '槍' in s and '手槍' not in s and False:
        return '武器'
    if any(k in s for k in ('輔助物品', '魔法奇物', '神器', '概念武裝', '法寶', '手錶插件', '帝具', '成長武器')):
        return '輔助物品'
    if '武器' in cat or '槍' in cat or '劍' in cat or '刀' in cat or '斧' in cat or '盾' in cat:
        return '武器'
    return '其他'


def build_data():
    docs = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'data', 'wupin', '*.json'))):
        d = json.load(io.open(p, encoding='utf-8'))
        src = d.get('source', '')
        rest = src[len('資源/物品/'):] if src.startswith('資源/物品/') else src
        top = rest.split('/')[0] if rest else ''
        items = []
        for si, s in enumerate(d.get('sections', [])):
            if s.get('kind') != 'items':
                continue
            for j, it in enumerate(s.get('items', [])):
                items.append({
                    'a': f'item-{si}-{j}',
                    'n': it.get('name', ''),
                    'e': it.get('essence'),
                    'p': it.get('price'),
                    'c': it.get('category'),
                    'z': it.get('size'),
                    'l': parse_level(it),
                    't': derive_type(d, it),
                    'st': [f"{x.get('k')} {x.get('v')}" for x in (it.get('stats') or [])][:4],
                    'x': ' '.join(y for y in (
                        it.get('text') or '',
                        ' '.join(f'{x.get("k", "")} {x.get("v", "")}' for x in (it.get('stats') or [])),
                        ' '.join(' '.join(z for z in ((a.get('name') or ''), (a.get('text') or '')) if z) for a in (it.get('abilities') or [])),
                    ) if y)[:240],
                })
        docs.append({'id': d.get('id'), 'name': d.get('name'), 'top': top, 'essence': d.get('essence'),
                     'type': d.get('type'), 'items': items})
    return docs


CSS = '''
body{margin:0;background:#f7f1e5;color:#1c1916;font-family:"Noto Serif TC","Microsoft JhengHei",serif;line-height:1.75}
main{max-width:1080px;margin:0 auto;padding:36px 24px 80px}
h1{font-size:2rem;margin:0 0 4px;letter-spacing:.04em}
.lead{color:#6b6258;font-size:.9rem;margin:8px 0 16px}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;position:sticky;top:0;background:#f7f1e5cc;backdrop-filter:blur(4px);padding:10px 0;z-index:5;border-bottom:1px solid #ddd2bd}
.btn{border:1px solid #cbbfa8;background:#fffdf7;color:#4a3f31;border-radius:999px;padding:4px 14px;cursor:pointer;font-family:inherit;font-size:.88rem}
.btn.on{background:#8c2f21;color:#fff;border-color:#8c2f21}
input[type=search],select{border:1px solid #cbbfa8;background:#fffdf7;border-radius:6px;padding:4px 10px;font-family:inherit;font-size:.9rem}
h2{font-size:1.35rem;margin:26px 0 8px;padding-bottom:6px;border-bottom:2px solid #8c2f21;letter-spacing:.06em}
h3{font-size:1.08rem;margin:18px 0 6px;color:#8c2f21;letter-spacing:.05em}
.pages{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:8px}
.pcard{background:#fffdf7;border:1px solid #d9cfbc;border-left:4px solid #8c2f21;border-radius:5px;padding:8px 12px;color:inherit;text-decoration:none;display:block}
.pcard b{font-size:1.05rem}
.pcard .cnt{float:right;color:#8c2f21;font-size:.82rem}
.chips{margin-top:4px;font-size:.78rem;color:#6b6258;line-height:1.9}
.chips a{color:#2f5d7c;text-decoration:none;border-bottom:1px dotted #9db6c9;margin-right:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:8px}
.icard{background:#fffdf7;border:1px solid #d9cfbc;border-radius:5px;padding:8px 12px;color:inherit;text-decoration:none;display:block}
.icard:hover{border-color:#8c2f21}
.icard .in{font-weight:700;font-size:1.02rem}
.badge{display:inline-block;font-size:.7rem;border:1px solid #cfdde3;background:#edf2f4;color:#2f5d7c;border-radius:3px;padding:0 5px;margin-left:5px;vertical-align:1px}
.badge.e{border-color:#dcb2a8;background:#fbeeea;color:#8c2f21}
.price{float:right;color:#8c2f21;font-size:.85rem;font-weight:700}
.im{font-size:.8rem;color:#6b6258;margin-top:2px}
.sx{font-size:.78rem;color:#6b6258}
.more{font-size:.76rem;color:#8c2f21}
'''

JS = r'''
var DATA = JSON.parse(document.getElementById('item-data').textContent);
var VIEW = 'orig', Q = '', ESS = '';
function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function hay(it){ return [(it.n||''),(it.c||''),(it.x||''),(it.t||''),(it.l||''),(it.p||''),(it.e||'')].join(' ').toLowerCase(); }
function match(it){ if(ESS && (it.e||'')!==ESS) return false; if(Q && !hay(it).includes(Q.toLowerCase())) return false; return true; }
function itemCard(it, rid){ return '<a class="icard" href="'+esc(rid)+'.html#'+esc(it.a)+'"><span class="price">'+esc(it.p||'')+'</span><span class="in">'+esc(it.n)+'</span>'
  + (it.e?'<span class="badge e">'+esc(it.e)+'</span>':'') + (it.l&&it.l!=='未標'?'<span class="badge">'+esc(it.l)+'</span>':'') + (it.c?'<span class="badge">'+esc(it.c)+'</span>':'')
  + '<div class="im">'+(it.z?'體積 '+esc(it.z)+' · ':'')+(it.t||'')+'</div>'
  + (it.st.length?'<div class="sx">'+esc(it.st.join(' ／ '))+'</div>':'')
  + '</a>'; }
function render(){
  var el = document.getElementById('view'); var html = '';
  var docs = DATA;
  if(VIEW==='orig'){
    var tops = []; docs.forEach(d=>{ if(!tops.includes(d.top)) tops.push(d.top); });
    tops.forEach(t=>{
      html += '<h2>'+esc(t)+'</h2><div class="pages">';
      docs.filter(d=>d.top===t).forEach(d=>{
        var its = d.items.filter(match);
        if(!its.length) return;
        html += '<div class="pcard"><a href="'+esc(d.id)+'.html"><b>'+esc(d.name)+'</b></a><span class="cnt">'+its.length+' 件</span><div class="chips">'
          + its.map(it=>'<a href="'+esc(d.id)+'.html#'+esc(it.a)+'">'+esc(it.n)+(it.p?' ›'+esc(it.p):'')+'</a>').join('') + '</div></div>';
      });
      html += '</div>';
    });
  } else {
    var dims = VIEW==='level' ? ['l','t'] : ['t','l'];
    var g1 = {}; docs.forEach(d=>d.items.forEach(it=>{ if(!match(it)) return; var k1=it[dims[0]]||'其他'; var k2=it[dims[1]]||'其他';
      ((g1[k1]=g1[k1]||{})[k2]=g1[k1][k2]||[]).push({it:it,rid:d.id}); }));
    var order1 = VIEW==='level' ? ['D','C','B','A','S','AA','SS','無支線','未標'] : ['武器','防具','消耗品','載具','輔助物品','附魔／改造','劇情物品','其他'];
    Object.keys(g1).sort((a,b)=>{var ia=order1.indexOf(a), ib=order1.indexOf(b); if(ia<0)ia=99; if(ib<0)ib=99; return ia-ib || a.localeCompare(b);}).forEach(k1=>{
      var sub = g1[k1]; var total = Object.values(sub).reduce((s,a)=>s+a.length,0);
      html += '<h2>'+esc(k1)+'（'+total+'）</h2>';
      Object.keys(sub).sort().forEach(k2=>{
        html += '<h3>'+esc(k2)+'（'+sub[k2].length+'）</h3><div class="grid">';
        sub[k2].forEach(p=>html += itemCard(p.it, p.rid));
        html += '</div>';
      });
    });
  }
  el.innerHTML = html || '<p class="lead">沒有符合的物品。</p>';
  document.querySelectorAll('#viewbar .btn').forEach(b=>{ b.classList.toggle('on', b.dataset.v===VIEW); });
}
document.getElementById('viewbar').addEventListener('click', function(e){ var b=e.target.closest('.btn'); if(!b) return; VIEW=b.dataset.v; render(); });
document.getElementById('q').addEventListener('input', function(e){ Q=e.target.value.trim(); render(); });
document.getElementById('ess').addEventListener('change', function(e){ ESS=e.target.value; render(); });
var pv = new URLSearchParams(location.search).get('view'); if(pv && ['orig','level','type'].indexOf(pv)>=0) VIEW=pv;
render();
'''


def main():
    docs = build_data()
    total_items = sum(len(d['items']) for d in docs)
    ess_set = sorted({it['e'] for d in docs for it in d['items'] if it['e']})
    out = ['<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>UHTRPG 物品總覽</title><style>' + CSS + '</style></head><body><main>',
           '<h1>UHTRPG 物品總覽</h1>',
           f'<div class="lead">物品 {total_items} 件／{len(docs)} 頁；同一批物品卡可切換「原文目錄（本質＞等級）」「依等級」「依類型」三種看法；點物品會開該物品所屬頁並定位。</div>',
           '<div class="bar" id="viewbar">',
           '<button class="btn on" data-v="orig">原文目錄（本質＞等級）</button>',
           '<button class="btn" data-v="level">依等級</button>',
           '<button class="btn" data-v="type">依類型</button>',
           '<input id="q" type="search" placeholder="搜物品名／類型／等級／價格／能力／摘要">',
           '<select id="ess"><option value="">全部本質</option>']
    for e in ess_set:
        out.append(f'<option>{esc(e)}</option>')
    out.append('</select></div><div id="view"></div>')
    out.append('<footer style="margin-top:40px;color:#9a8f7c;font-size:.78rem">由 build/make_items_overview.py 產生 · UHTRPG 資源資料 v1</footer>')
    out.append('<script type="application/json" id="item-data">' + json.dumps(docs, ensure_ascii=False) + '</script>')
    out.append('<script>' + JS + '</script></main></body></html>')
    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(out))
    print('wrote', OUT, 'docs', len(docs), 'items', total_items)


if __name__ == '__main__':
    main()
