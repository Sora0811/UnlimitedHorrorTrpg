from __future__ import annotations
import hashlib
import json
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'source'/'D級輔助物品.htm'
LEDGER=ROOT/'block-ledger.json'
OUT=ROOT/'round2-element-audit.json'
SIGNAL_TAGS={'h1','h2','h3','h4','h5','h6','ul','ol','li','table','thead','tbody','tfoot','tr','td','th','caption','a','br','hr','img','div','pre','blockquote','iframe','object','svg'}
class Scan(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=False); self.in_body=False; self.tags=Counter(); self.stack=[]; self.p_depth=0; self.nonwhite_outside_p=0; self.nonwhite_o_p=0
 def handle_starttag(self,tag,attrs):
  if tag=='body': self.in_body=True
  if not self.in_body:return
  self.tags[tag]+=1
  if tag=='p': self.p_depth+=1
  self.stack.append(tag)
 def handle_startendtag(self,tag,attrs): self.handle_starttag(tag,attrs); self.handle_endtag(tag)
 def handle_endtag(self,tag):
  if tag=='body': self.in_body=False
  if not self.in_body and tag!='body': return
  if tag=='p' and self.p_depth: self.p_depth-=1
  if tag in self.stack:
   i=len(self.stack)-1-self.stack[::-1].index(tag); del self.stack[i:]
 def handle_data(self,data):
  if not self.in_body or not data.strip(): return
  if self.p_depth==0: self.nonwhite_outside_p+=len(data.strip())
  if 'o:p' in self.stack: self.nonwhite_o_p+=len(data.strip())
raw=SRC.read_bytes(); source_text=raw.decode('utf-8-sig',errors='strict')
scan=Scan(); scan.feed(source_text); scan.close()
ledger_bytes=LEDGER.read_bytes(); ledger=json.loads(ledger_bytes.decode('utf-8'))
ledger_p=sum(b.get('tag')=='p' for b in ledger['blocks'])
ledger_comment_blocks=sum(b.get('tag')=='#comment' for b in ledger['blocks'])
nested_comments=sum(m.get('tag')=='#comment' for b in ledger['blocks'] for m in b.get('markers',[]))
result={
 'audit_version':'source-element-audit-0.1',
 'source':{'path':'D級輔助物品.htm','commit':ledger['source']['commit'],'sha256':hashlib.sha256(raw).hexdigest(),'byte_length':len(raw)},
 'html_body_element_counts':dict(sorted(scan.tags.items())),
 'candidate_boundary_relevant_tags':{tag:scan.tags.get(tag,0) for tag in sorted(SIGNAL_TAGS)},
 'ledger_block_tag_counts':dict(sorted(Counter(b.get('tag','?') for b in ledger['blocks']).items())),
 'ledger_nested_comment_marker_count':nested_comments,
 'checks':{
  'source_p_count_matches_ledger_p_blocks':scan.tags.get('p',0)==ledger_p,
  'visible_nonwhitespace_text_outside_p_count':scan.nonwhite_outside_p,
  'nonwhitespace_text_inside_o_p_count':scan.nonwhite_o_p,
  'source_hash_matches_ledger':hashlib.sha256(raw).hexdigest()==ledger['source']['sha256'],
  'unsupported_boundary_relevant_tags_present':[tag for tag in sorted(SIGNAL_TAGS) if scan.tags.get(tag,0)>0]
 }
}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(result['checks'],ensure_ascii=True))
print('body_tags',json.dumps(result['html_body_element_counts'],ensure_ascii=True))
