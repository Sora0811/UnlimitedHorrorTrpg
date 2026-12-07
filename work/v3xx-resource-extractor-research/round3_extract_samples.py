from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parent
LEDGER_PATH=ROOT/'block-ledger.json'
CANDIDATES_PATH=ROOT/'entry-boundary-candidates.json'
OUT=ROOT/'round3-field-trials.json'
VERSION='0.1.0'
COMMON_LABELS={'本質','價格','分類','體積','重量','描述','前提'}
LABEL_RE=re.compile(r'^([^：:]{1,24})([：:])([\s\S]*)$')
SAMPLE_NUMBERS=[1,9,20]

ledger_bytes=LEDGER_PATH.read_bytes(); candidates_bytes=CANDIDATES_PATH.read_bytes()
ledger=json.loads(ledger_bytes.decode('utf-8')); candidates=json.loads(candidates_bytes.decode('utf-8'))
by_block={b['block_index']:b for b in ledger['blocks']}
records=[]
for sample_no in SAMPLE_NUMBERS:
    c=candidates['candidates'][sample_no-1]
    a,z=c['content_block_range_inclusive']
    name_block=c['candidate_name']['block_index']
    block_records=[]; occurrences=[]; unknown=[]
    for idx in range(a,z+1):
        b=by_block[idx]
        raw=b.get('text_raw',''); visible=b.get('text_visible','')
        base={
            'source_block':idx,
            'locator':b['locator'],
            'tag':b['tag'],
            'text_raw':raw,
            'text_visible':visible,
            'source_markers':b.get('markers',[])
        }
        if idx==name_block:
            parsed={'classification':'resource_name','value_raw':raw,'display_for_review':visible.strip(),'basis':'first_nonempty paragraph after the preceding separator; title candidate accepted for this trial'}
            occ={'source_block':idx,'field_kind':'name','label_raw':None,'value_raw':raw,'value_visible':visible,'interpretation':'resource name','interpretation_status':'trial recognition'}
            occurrences.append(occ)
        else:
            m=LABEL_RE.match(raw)
            if m:
                label=m.group(1); delimiter=m.group(2); value_raw=m.group(3)
                vm=LABEL_RE.match(visible)
                value_visible=vm.group(3) if vm else None
                family='observed_common_metadata_label' if label in COMMON_LABELS else 'specialized_label_candidate'
                semantic='field_label_observed' if family=='observed_common_metadata_label' else 'possible_effect_rule_section_or_special_stat; semantic role not fixed'
                parsed={'classification':'labeled_occurrence','label_raw':label,'delimiter_raw':delimiter,'value_raw':value_raw,'value_visible':value_visible,'label_family_candidate':family,'semantic_interpretation':semantic,'interpretation_status':'observed label; semantics provisional'}
                occ={'source_block':idx,'field_kind':family,'label_raw':label,'delimiter_raw':delimiter,'value_raw':value_raw,'value_visible':value_visible,'interpretation':semantic,'interpretation_status':'observed label; semantics provisional'}
                occurrences.append(occ)
            else:
                parsed={'classification':'unclassified_content','reason':'block does not start with a label-colon pattern; retained without inferring a field or rewriting its meaning'}
                if sample_no==1 and idx==11:
                    parsed['possible_relation']={'target_block':10,'status':'candidate_only','reason':'appears immediately after the labeled 供氧 block; may be a continuation or a separate purchase option'}
                if sample_no==20 and 245<=idx<=251:
                    parsed['possible_relation']={'target_block':244,'status':'candidate_only','reason':'contiguous prose follows the 遙控 label block; section membership is not confirmed'}
                unknown.append({'source_block':idx,'locator':b['locator'],'text_raw':raw,'text_visible':visible,'reason':parsed['reason'],'possible_relation':parsed.get('possible_relation')})
        base['extraction']=parsed
        block_records.append(base)
    records.append({
        'sample_number':sample_no,
        'candidate_entry_number':sample_no,
        'entry_status':'human-reviewed boundary candidate; field semantics still under trial',
        'candidate_name':c['candidate_name']['display_text_trimmed'],
        'content_block_range_inclusive':[a,z],
        'preceding_separator_block':c['preceding_separator_block'],
        'following_separator_block':c['following_separator_block'],
        'occurrences_in_source_order':occurrences,
        'unclassified_blocks':unknown,
        'source_blocks_in_source_order':block_records,
        'warnings':[
            'No missing field values have been filled in.',
            'Numeric values and units remain in raw strings; compound numeric text was not decomposed.',
            'Specialized labels are recorded as occurrences; their meaning is not normalized into a global schema.'
        ]
    })
result={
 'trial_version':'v3xx-small-field-trial-0.1',
 'extractor_version':VERSION,
 'source':ledger['source'],
 'input_artifacts':{
    'block_ledger_sha256':hashlib.sha256(ledger_bytes).hexdigest(),
    'candidate_list_sha256':hashlib.sha256(candidates_bytes).hexdigest()
 },
 'method':{
    'scope':'three selected entries only; all source blocks are read from the existing block ledger',
    'selection':[{'candidate_entry_number':1,'reason':'ordinary item with basic fields and multiple named effect candidates'}, {'candidate_entry_number':9,'reason':'has an explicit prerequisite plus named behavior blocks'}, {'candidate_entry_number':20,'reason':'specialized device with weapon data, mixed stats, section-like text and unclassified prose'}],
    'label_rule':'recognize only a leading label followed by full-width or ASCII colon; do not infer labels from prose',
    'common_label_candidates':sorted(COMMON_LABELS),
    'value_policy':'preserve exact text_raw after delimiter; keep visible decoded rendering separately; do not normalize values or units'
 },
 'samples':records
}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'samples':len(records),'source_blocks':sum(len(s['source_blocks_in_source_order']) for s in records),'occurrences':sum(len(s['occurrences_in_source_order']) for s in records),'unclassified_blocks':sum(len(s['unclassified_blocks']) for s in records)},ensure_ascii=True))
