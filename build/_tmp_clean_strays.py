# -*- coding: utf-8 -*-
"""整理三份 REG 的子段號措辭。"""
import io

fixes = {
 'work/experiment/v6/reg/title_死亡騎士.md': [
  ('在 HTML p162+1、無 p 段號', '在 HTML 游離文字（子段號 p162+1）'),
  ('落在 HTML p162+1', '落在 HTML 游離文字（子段號 p162+1）'),
  ('標題p162+1', '標題 p162+1'),
 ],
 'work/experiment/v6/reg/title_信息員.md': [
  ('HTML p45+1「自衛程序」', 'HTML 游離文字「自衛程序」（子段號 p45+1）'),
  ('自衛程序的本體名稱在 HTML p45+1（p45–p46 之間），p45+1；', '自衛程序的本體名稱在 HTML 游離文字（p45–p46 之間，子段號 p45+1）；'),
  ('HTML p45+1 位於 p45 與 p46 之間', 'HTML 游離文字「自衛程序」位於 p45 與 p46 之間（子段號 p45+1）'),
  ('是否接受p45+1 命名', '是否接受子段號命名'),
  ('**HTML p45+1：1 處（「自衛程序」，p45–p46 之間，p45+1）；已列 §5 並註明**', '**HTML 游離文字：1 處（「自衛程序」，p45–p46 之間，子段號 p45+1）；已列 §5 並註明**'),
  ('本表名稱以該 span 為準', '本表名稱以該游離文字為準'),
 ],
 'work/experiment/v6/reg/bloodline_刺客_刺客信條.md': [
  ('未被 parse_blocks 收錄、p5+1～p5+7（§7 #1）', '未被 parse_blocks 收錄（子段號 p5+1～p5+7；§7 #1）'),
  ('於p5+1～p5+7', '於 p5+1～p5+7'),
  ('位於p5+1～p5+7', '位於 p5+1～p5+7'),
  ('詳述p5+1～p5+7', '詳述 p5+1～p5+7'),
  ('非 p 的 span', '非 p 的游離文字'),
  ('該 span', '該游離文字'),
  ('這個 span', '這個游離文字'),
 ],
}
for f, pairs in fixes.items():
    t = io.open(f, encoding='utf-8').read()
    for a, b in pairs:
        t = t.replace(a, b)
    io.open(f, 'w', encoding='utf-8').write(t)
print('wording cleaned')
