# -*- coding: utf-8 -*-
import io
p = 'build/render_resource.py'
s = io.open(p, encoding='utf-8').read()
start_mark = "    out.append('''<script>\n(function(){\n  var RES = JSON.parse(document.getElementById('uhtrpg-resource').textContent);\n  var CFG = RES.level_preview;"
i = s.find(start_mark)
assert i >= 0, 'start not found'
end_mark = "  window.showLevel(CUR);\n})();\n</script>''')"
j = s.find(end_mark, i)
assert j >= 0, 'end not found'
j2 = j + len(end_mark)
new = """    out.append('''<script>
(function(){
  var DATA = {};
  try { DATA = JSON.parse((document.getElementById('preview-data') || {}).textContent || '{}'); } catch (e) {}
  var KEYS = Object.keys(DATA);
  if (!KEYS.length) return;
  var CUR = KEYS[0];
  window.showLevel = function(lv){
    if (!DATA[lv]) return;
    CUR = lv;
    var body = document.getElementById('lvl-pre-body');
    if (body) body.innerHTML = DATA[lv].html;
    document.querySelectorAll('.lvl-pre-btn').forEach(function(b){ b.classList.toggle('on', b.getAttribute('data-level') === lv); });
    var st = document.getElementById('lvl-pre-status');
    if (st) st.textContent = '目前檢視：' + lv + ' 級（列出本級以上已取得的內容；紅色刪除線為已被替換的舊句段）';
  };
  window.copyPreview = function(){
    var d = DATA[CUR]; if (!d) return;
    var text = d.copy;
    function done(){ var st = document.getElementById('lvl-pre-status'); if (st) st.textContent = '已複製 ' + CUR + ' 級（' + text.length + ' 字）'; }
    function fallback(){ var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch(e){} document.body.removeChild(ta); done(); }
    if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, fallback); } else { fallback(); }
  };
  window.showLevel(CUR);
})();
</script>''')"""
s = s[:i] + new + s[j2:]
io.open(p, 'w', encoding='utf-8').write(s)
print('preview JS replaced')
