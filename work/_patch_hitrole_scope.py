# -*- coding: utf-8 -*-
import io

p = 'reader/script.js'
s = io.open(p, encoding='utf-8').read()
old = "        const ctx = cn.slice(Math.max(0, idx - 45), idx + tk.length + 35);"
new = """        const before = cn.slice(0, idx);
        const mStart = Math.max(before.lastIndexOf('。'), before.lastIndexOf('！'), before.lastIndexOf('？'), before.lastIndexOf('!'), before.lastIndexOf('?'), before.lastIndexOf('；'), before.lastIndexOf(';'), before.lastIndexOf('\\n'));
        const afterIdx = idx + tk.length;
        let mEnd = -1;
        for (const ch of ['。', '！', '？', '!', '?', '；', ';', '\\n']) {
          const p2 = cn.indexOf(ch, afterIdx);
          if (p2 >= 0 && (mEnd < 0 || p2 < mEnd)) mEnd = p2;
        }
        const ctx = cn.slice(mStart + 1, mEnd < 0 ? cn.length : mEnd + 1);"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('js hitrole ctx patched')

p2 = 'work/_site_audit_2027.py'
t = io.open(p2, encoding='utf-8').read()
old2 = "            ctx = content[max(0, idx - 45):idx + len(tk) + 35]"
new2 = """            b4 = content[:idx]
            mStart = max([b4.rfind(ch) for ch in ('。', '！', '？', '!', '?', '；', ';', '\\n')])
            a4 = idx + len(tk)
            ends = [content.find(ch, a4) for ch in ('。', '！', '？', '!', '?', '；', ';', '\\n')]
            ends = [e for e in ends if e >= 0]
            mEnd = min(ends) if ends else len(content)
            ctx = content[mStart + 1:mEnd + 1]"""
print('audit count', t.count(old2))
assert t.count(old2) == 1
t = t.replace(old2, new2)
io.open(p2, 'w', encoding='utf-8').write(t)
print('audit hitrole ctx patched')
