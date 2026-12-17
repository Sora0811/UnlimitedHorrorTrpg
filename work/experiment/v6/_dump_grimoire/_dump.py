import sys, os
sys.path.insert(0,'build')
import rule_digest as R
names = ['阿爾特水晶-ALTOCRYSTARIUM','死靈之書','奧術神座','抱朴子','槍火之章','恩至尊魔法師手札','第七之書','至衡之書','天之滅龍魔導書','劍魔魔導書']
base = 'work/experiment/v6/_dump_grimoire'
for nm in names:
    rel = '資源/魔導書/' + nm
    b = R.parse_blocks(rel)
    st = R.parse_strays(rel)
    with open(os.path.join(base, nm + '.txt'), 'w', encoding='utf-8') as f:
        f.write(f'NAME: {nm}\nPARAS: {len(b)}  STRAYS: {len(st)}\n')
        for n,k,t in b:
            f.write(f'p{n}|{k}|{t}\n')
        if st:
            f.write('--- STRAYS ---\n')
            for s in st:
                f.write(repr(s) + '\n')
    print(nm, len(b), len(st))
