# -*- coding: utf-8 -*-
CONFIG = {
    '你是那樣拉風的男人': {'tables': {}},
    '業務員': {'tables': {}},
    '馴獸師': {'tables': {'main': [
        {'start': 30, 'end': 47, 'head_price': True},
    ]}},
    '肌肉支配者': {'tables': {'main': [
        {'start': 12, 'end': 65},
    ]}},
    '島田忍術': {'tables': {'main': [
        {'start': 12, 'end': 96},
    ]}},
    '人偶使': {'tables': {'main': [
        {'grouped': True, 'start': 62, 'end': 78},
    ]}},
    '紋章劍術': {'tables': {}},
    '魔弓術': {'tables': {'main': [
        {'start': 12, 'end': 176, 'entities': {
            '紅雀珊瑚之箭': '紅雀珊瑚之箭（箭矢）',
            '犬薔薇之箭': '犬薔薇之箭（箭矢）',
            '石榴之箭': '石榴之箭（箭矢）',
            '金穗花之箭': '金穗花之箭（箭矢）',
        }},
    ]}},
    '人狩': {'tables': {'main': [
        {'start': 31, 'end': 214},
    ]}},
    '福音傳道者': {'tables': {'main': [
        {'start': 54, 'end': 245},
    ]}},
    '魔法職人': {'tables': {'main': [
        {'start': 42, 'end': 404, 'entities': {
            '移山填海': '巨型石像',
            '雷光斷界': '傳送門',
            '天命玄鳥': '精神體巨鳥',
            '雷分身': '分身',
        }},
    ]}},
    '魔法殺手': {'tables': {'main': [
        {'start': 41, 'end': 104},
    ]}},
    '符咒術': {
        'tables': {'main': [
            {'start': 61, 'end': 140, 'entity_suffix': '（成品）'},
        ]},
        'sec4': {'main': [
            {'start': 12, 'end': 60, 'relation': '裝備',
             'mother': '符咒術（丹砂・符紙購買清單）',
             'reason_tpl': '類別：{類別}；{描述}{制符}', 'with_spec': False},
            {'start': 61, 'end': 140, 'relation': '生成',
             'mother': '符咒術（符咒圖紙：{name}）',
             'reason_tpl': '符咒成品；類別：{類別}；專業：{專業}；製造DC：{製造DC}',
             'with_spec': True, 'name_suffix': '（成品）'},
        ]},
    },
    '藥師': {
        'tables': {'main': [
            {'start': 127, 'end': 272, 'entity_suffix': '（藥劑成品）'},
        ]},
        'sec4': {'main': [
            {'start': 15, 'end': 124, 'relation': '裝備',
             'mother': '藥師（鍊金工具、材料與配方購買權）',
             'reason_tpl': '分類：{分類}；體積：{體積}；{描述}{基礎效用}{塗抹}',
             'with_spec': False},
            {'start': 127, 'end': 272, 'relation': '生成',
             'mother': '藥師（鍊金配方：{name}）',
             'reason_tpl': '配方成品；{描述}', 'with_spec': True,
             'name_suffix': '（藥劑成品）'},
        ]},
    },
}
