from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEDGER = ROOT / "block-ledger.json"
OUT_JSON = ROOT / "entry-boundary-candidates.json"
OUT_MD = ROOT / "ROUND2_ENTRY_CANDIDATES.md"
LABEL = re.compile(r"^\s*([^：:]{1,20})[：:]")

ledger_bytes = LEDGER.read_bytes()
ledger = json.loads(ledger_bytes.decode("utf-8"))
blocks = ledger["blocks"]
by_id = {b["block_index"]: b for b in blocks}
separators = [b for b in blocks if b["kind"] == "separator_candidate" and b["tag"] == "p"]

candidates = []
for n, (left, right) in enumerate(zip(separators, separators[1:]), 1):
    start_id = left["block_index"] + 1
    end_id = right["block_index"] - 1
    segment = [by_id[i] for i in range(start_id, end_id + 1) if i in by_id]
    visible = [b for b in segment if b.get("text_visible", "").strip()]
    title = visible[0] if visible else None
    following = visible[1:4] if title else []
    following_signals = []
    for b in following:
        m = LABEL.match(b.get("text_visible", ""))
        following_signals.append({"block_index": b["block_index"], "label_prefix_candidate": m.group(1).strip() if m else None})
    marker_locations = []
    for b in segment:
        if b["tag"] == "#comment":
            marker_locations.append({"block_index": b["block_index"], "locator": b["locator"], "marker": b.get("attributes", {}).get("comment", "")})
        for marker in b.get("markers", []):
            if marker.get("tag") == "#comment":
                marker_locations.append({"block_index": b["block_index"], "locator": marker["locator"], "marker": marker.get("text_raw", "")})
    empty_ids = [b["block_index"] for b in segment if b.get("parse_status") == "empty_content_block"]
    candidates.append({
        "candidate_number": n,
        "status": "needs_human_confirmation",
        "content_block_range_inclusive": [start_id, end_id],
        "preceding_separator_block": left["block_index"],
        "following_separator_block": right["block_index"],
        "candidate_name": {
            "block_index": title["block_index"] if title else None,
            "locator": title["locator"] if title else None,
            "text_raw": title.get("text_raw") if title else None,
            "display_text_trimmed": title.get("text_visible", "").strip() if title else None,
            "classification": "first_nonempty_paragraph_after_separator; not confirmed as semantic title"
        },
        "boundary_evidence": {
            "left_marker_rule": "paragraph consisting only of four or more equals signs (candidate signal)",
            "right_marker_rule": "next paragraph consisting only of four or more equals signs (candidate signal)",
            "first_following_label_prefix_candidates": following_signals,
            "strength": "strong_structure" if title and sum(x["label_prefix_candidate"] is not None for x in following_signals) >= 2 else "review"
        },
        "comment_markers_inside_range": marker_locations,
        "empty_block_indices_inside_range": empty_ids
    })

last_sep = separators[-1]
trailing_ids = list(range(last_sep["block_index"] + 1, len(blocks) + 1))
trailing = []
for i in trailing_ids:
    b = by_id[i]
    trailing.append({"block_index": i, "tag": b["tag"], "kind": b["kind"], "locator": b["locator"], "text_visible": b.get("text_visible", ""), "status": "unassigned_after_terminal_separator"})

result = {
    "candidate_list_version": "v3xx-entry-boundaries-0.1",
    "generator_version": "0.1.0",
    "input_ledger_sha256": hashlib.sha256(ledger_bytes).hexdigest(),
    "source": ledger["source"],
    "method": {
        "input": "existing ordered block ledger only; source HTML was not reparsed for this candidate generation",
        "split_signal": "separator_candidate paragraphs made only of equals signs; each adjacent pair defines a candidate interval",
        "name_signal": "first nonempty visible paragraph after the left separator; candidate only, not accepted title",
        "field_signal": "up to three following paragraphs are checked only for label-colon shape as structural support; no field schema is assigned",
        "empty_and_comment_policy": "retain within interval and expose locators; never use EndFragment comment as a separator"
    },
    "summary": {"separator_candidate_count": len(separators), "entry_candidate_count": len(candidates), "terminal_separator_block": last_sep["block_index"], "trailing_unassigned_blocks": trailing_ids},
    "separator_blocks": [{"block_index": b["block_index"], "locator": b["locator"], "text_length_trimmed": len(b.get("text_visible", "").strip())} for b in separators],
    "candidates": candidates,
    "trailing_unassigned": trailing
}
OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

rows = [
    "# 第 2 輪：條目邊界候選清單",
    "",
    "此清單只由現有 `block-ledger.json` 產生；未再解析 HTML 欄位。每筆都是**待人工確認的候選**，不是已確認資源或抽取通過結果。",
    "",
    f"來源 commit：`{ledger['source']['commit']}` ；來源 SHA-256：`{ledger['source']['sha256']}`  ",
    f"輸入帳本 SHA-256：`{result['input_ledger_sha256']}`  ",
    f"邊界方法：相鄰純等號 `<p>` 候選之間形成一段；段內第一個非空可見 `<p>` 是名稱候選。共 {len(separators)} 個分隔候選、{len(candidates)} 段候選。",
    "",
    "| # | 名稱候選（待人工確認） | 名稱區塊 | 條目候選區塊（含首尾） | 左／右分隔區塊 | 後續結構訊號 | 註記 |",
    "|---:|---|---:|---:|---:|---|---|"
]
for c in candidates:
    title = c["candidate_name"]
    name = (title["display_text_trimmed"] or "（無名稱候選）").replace("|", "\\|").replace("\n", " ")
    start, end = c["content_block_range_inclusive"]
    signals = ", ".join(x["label_prefix_candidate"] or "未呈現標籤冒號" for x in c["boundary_evidence"]["first_following_label_prefix_candidates"])
    comments = len(c["comment_markers_inside_range"])
    notes = "待人工確認名稱與範圍"
    if comments:
        notes += f"；區間含 {comments} 個非可見註解標記"
    if name == "脈衝":
        notes += "；名稱較短泛用，優先人工核對"
    if c["candidate_number"] == 17:
        notes += "；block 202/203 含巢狀 o:p 文字，原文有收錄但 inline 樹已展平"
    rows.append(f"| {c['candidate_number']} | {name} | {title['block_index']} | {start}–{end} | {c['preceding_separator_block']}／{c['following_separator_block']} | {signals} | {notes} |")
rows += [
    "",
    "## 未分配尾段",
    "",
    f"最後一個分隔候選在 block {last_sep['block_index']}；其後 block {', '.join(map(str, trailing_ids))} 沒有形成下一筆非空名稱候選。block {last_sep['block_index']} 保留作終止分隔候選；尾端空白段及註解仍保留於 JSON 的 `trailing_unassigned`，不併入前一筆或臆造新條目。",
    "",
    "## 人工核對重點",
    "",
    "- 所有名稱都是無語義標籤的段落，頁面沒有 `<h1>`–`<h6>`；需人工確認其是否為正式條目名稱。",
    "- 等號分隔段長度不一；本清單保留分隔區塊索引，不假設固定長度。",
    "- `EndFragment` 註解是非可見來源標記，會出現在候選段中或段落內；不作條目邊界依據。",
    "- 候選 17（光學迷彩）block 202/203 對應來源行 844/846 的巢狀 `<o:p>` 文字；字元有進入所屬 `<p>` 的帳本文字，但 inline 樹未保留，後續欄位切分須人工核對。",
    "- 表格、清單及連結型內容在本頁 HTML 元素盤點中未見；`span`/`font` 內文已按順序落入所屬段落文字，但帳本沒有保存每個 inline tag 的完整巢狀樹。",
    "- 本清單沒有驗證欄位完整性、效果語義或正文守恆；第 2 輪逐項解析/核對仍須由人工審核每段及其未知內容。",
    ""
]
OUT_MD.write_text("\n".join(rows), encoding="utf-8", newline="\n")
print(json.dumps(result["summary"], ensure_ascii=True))
