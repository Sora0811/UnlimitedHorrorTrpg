# -*- coding: utf-8 -*-
import io

p = 'build/make_reader_site.py'
s = io.open(p, encoding='utf-8').read()

old1 = '''def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for f in ("style.css", "dtree.js", "dtree.css"):
        shutil.copy(ROOT / "Resource" / f, OUT / f)
'''
new1 = '''def build():
    # 非破壞式重建：保留 reader/samples（資源樣張）與 v6-preview；只重建舊 md-v2 頁面與共用檔
    OUT.mkdir(parents=True, exist_ok=True)
    for _sub in ("資源", "規則", "guide", "tips"):
        _p = OUT / _sub
        if _p.exists():
            shutil.rmtree(_p)
    for _f in ("terms.json", "search-index.json", "tags.html", "left.htm", "index.html", "script.js", "style.css"):
        _p = OUT / _f
        if _p.exists():
            _p.unlink()

    for f in ("dtree.js", "dtree.css"):
        shutil.copy(ROOT / "Resource" / f, OUT / f)
'''
assert s.count(old1) == 1
s = s.replace(old1, new1)

i = s.find('    js = (ROOT / "Resource" / "script.js").read_text(encoding="utf-8")')
jmark = '    (OUT / "script.js").write_text(js, encoding="utf-8")\n'
j = s.find(jmark, i)
assert i > 0 and j > i
new_js = '''    # 搜尋/導覽 script 的正式來源：web/reader_script.js（不再由 Resource/script.js + 舊內嵌 SEARCH_JS 拼出）
    _web_js = ROOT / "web" / "reader_script.js"
    if _web_js.is_file():
        shutil.copy(_web_js, OUT / "script.js")
    else:
        shutil.copy(ROOT / "Resource" / "script.js", OUT / "script.js")
'''
s = s[:i] + new_js + s[j + len(jmark):]

i = s.find('    css = (OUT / "style.css").read_text(encoding="utf-8")')
j2 = s.find('    (OUT / "style.css").write_text(css, encoding="utf-8")\n', i)
assert i > 0 and j2 > i
new_css = '''    # style.css 的正式來源：web/reader_style.css
    _web_css = ROOT / "web" / "reader_style.css"
    if _web_css.is_file():
        shutil.copy(_web_css, OUT / "style.css")
    else:
        shutil.copy(ROOT / "Resource" / "style.css", OUT / "style.css")
'''
s = s[:i] + new_css + s[j2 + len('    (OUT / "style.css").write_text(css, encoding="utf-8")\n'):]

io.open(p, 'w', encoding='utf-8').write(s)
print('make_reader_site patched for M1')
