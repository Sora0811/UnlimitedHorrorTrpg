import sys, json
sys.path.insert(0,'build')
import rule_digest as R
from pathlib import Path
paths = {
'暗器使':'資源/稱號/戰士類/暗器使','魔法職人':'資源/稱號/施法類/魔法職人','藥師':'資源/稱號/流派/心智流派/藥師','福音傳道者':'資源/稱號/光明類/福音傳道者','人狩':'資源/稱號/黑暗類/人狩','魔弓術':'資源/稱號/流派/遠程流派/魔弓術','魔法殺手':'資源/稱號/刺客類/魔法殺手','符咒術':'資源/稱號/流派/心智流派/符咒術','紋章劍術':'資源/稱號/施法類/紋章劍術','島田忍術':'資源/稱號/戰士類/島田忍術','人偶使':'資源/稱號/施法類/人偶使','肌肉支配者':'資源/稱號/流派/黑暗流派/肌肉支配者','馴獸師':'資源/稱號/技巧類/馴獸師','業務員':'資源/稱號/技巧類/業務員','你是那樣拉風的男人':'資源/稱號/技巧類/你是那樣拉風的男人',
}
out = Path('work/experiment/v6/_r2b_g6')
for n, rel in paths.items():
    d = {str(i): t for i, off, t in R.parse_blocks(rel)}
    st = R.parse_strays(rel)
    json.dump({'blocks':d,'strays':st}, open(out/f'{n}.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
print('done')
