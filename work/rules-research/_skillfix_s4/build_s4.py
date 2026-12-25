import io, json, re, sys, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"D:\Codex\UHTRPG rulebook"
sys.path.insert(0, os.path.join(ROOT, "build"))
import rule_digest as R

DRY = "--write" not in sys.argv

STANDARD = {
    "動作": "action",
    "能耗": "cost",
    "消耗": "cost",
    "射程": "range",
    "範圍": "area",
    "目標": "target",
    "持續": "duration",
    "描述": "text",
    "效果": "effect",
}
EFFECT_KEEP_LABEL = {"被動", "被動效果", "啞穴", "睡穴", "麻穴"}
NOTE_LABELS = {"前提", "特殊", "研發"}
PRICE_LABELS = {"價格"}
LABEL_RE = re.compile(r"^([^\s：:，。；、]{1,6})：", re.S)

# (file, source, [(skill name, first_content_block_index, end_index_exclusive, plain_key)])
FILES = [
    (
        "八卦掌",
        "資源/稱號/流派/肉搏流派/八卦掌",
        [
            ("八卦掌・暗勁入體", 16, 26, None),
            ("八卦掌・點穴法", 27, 38, None),
            ("八卦劈空掌", 39, 48, None),
            ("八卦掌・點穴法進階", 49, 65, None),
            ("八卦掌・迴天", 66, 78, None),
            ("八卦六十四掌", 79, None, None),
        ],
    ),
    (
        "琴絃師",
        "資源/稱號/戰士類/琴絃師",
        [
            ("靜默之舞", 56, 66, None),
            ("死神之網", 68, 72, None),
            ("死亡演奏", 73, 80, None),
            ("靜默之踏", 81, 94, None),
            ("靜默舞踏", 95, 108, None),
            ("病蜘蛛", 109, None, None),
        ],
    ),
    (
        "獵人",
        "資源/稱號/戰士類/獵人",
        [
            ("血與刀", 55, 56, "effect"),
            ("嗜血屠戮", 57, 58, "effect"),
            ("老練獵人", 59, 60, "effect"),
            ("詭術兵器", 61, 62, "effect"),
            ("火與血", 63, None, "effect"),
        ],
    ),
    (
        "疾風劍術",
        "資源/稱號/流派/白刃流派/疾風劍術",
        [
            ("斬鋼閃", 17, 27, None),
            ("踏前斬", 28, 37, None),
            ("風之障壁", 38, 49, None),
            ("狂風絕息斬", 50, None, None),
        ],
    ),
    (
        "名偵探",
        "資源/稱號/技巧類/名偵探",
        [
            ("偵探智慧", 3, 5, "text"),
        ],
    ),
]


def split_label(text):
    m = LABEL_RE.match(text)
    if not m:
        return None, text
    return m.group(1), text[m.end():]


def parse_skill(blocks, start, end, plain_key):
    """Return dict of fields + notes list for blocks[start:end]."""
    fields = {}
    notes = []
    last_key = None
    order = []

    def add(key, value, keep_label=False, label=None):
        nonlocal last_key
        value = value.strip()
        if not value:
            return
        if keep_label and label:
            chunk = f"{label}：{value}"
        else:
            chunk = value
        if key in fields and fields[key]:
            fields[key] = fields[key] + "\n\n" + chunk
        else:
            fields[key] = chunk
            order.append(key)
        last_key = key

    for i in range(start, end if end is not None else len(blocks)):
        t, off, raw = blocks[i]
        text = raw.strip()
        if not text:
            continue
        label, value = split_label(text)
        if label is not None and label in STANDARD:
            add(STANDARD[label], value, label=label)
        elif label is not None and label in EFFECT_KEEP_LABEL:
            add("effect", value, keep_label=True, label=label)
        elif label is not None and label in NOTE_LABELS:
            notes.append(f"{label}：{value.strip()}")
            last_key = None
        elif label is not None and label in PRICE_LABELS:
            last_key = None  # keep existing price untouched
        elif label is not None and len(label) <= 4:
            raise SystemExit(f"unknown label {label!r} in block {i}: {text[:80]!r}")
        else:
            # untagged paragraph: continuation
            if last_key is None:
                if plain_key is None:
                    raise SystemExit(f"orphan paragraph block {i}: {text[:80]!r}")
                last_key = plain_key
                fields.setdefault(plain_key, "")
            if fields.get(last_key):
                fields[last_key] += "\n\n" + text
            else:
                fields[last_key] = text
                order.append(last_key)
    return fields, notes


def main():
    for fname, source, ops in FILES:
        path = os.path.join(ROOT, "data", "title", f"title_{fname}.json")
        with io.open(path, encoding="utf-8", newline="") as fh:
            raw_text = fh.read()
        crlf = "\r\n" in raw_text
        trailing_nl = raw_text.endswith("\n")
        data = json.loads(raw_text)
        blocks = R.parse_blocks(source)
        # locate skill items by name across sections
        skill_items = []
        for sec in data.get("sections", []):
            if sec.get("kind") == "skills":
                skill_items.extend(sec.get("items", []))
        for name, start, end, plain_key in ops:
            matches = [it for it in skill_items if it.get("name") == name]
            if len(matches) != 1:
                raise SystemExit(f"{fname}: skill {name!r} matched {len(matches)}")
            item = matches[0]
            fields, notes = parse_skill(blocks, start, end, plain_key)
            for key, value in fields.items():
                old = item.get(key)
                if old not in (None, ""):
                    # keep existing non-null content; report if it differs
                    if old != value:
                        print(f"  [keep-existing] {name}.{key}: existing={old[:60]!r} parsed={value[:60]!r}")
                    continue
                item[key] = value
            if notes:
                existing = item.get("note")
                note_text = "；".join(notes)
                if existing in (None, ""):
                    item["note"] = note_text
                else:
                    if existing != note_text:
                        print(f"  [keep-existing-note] {name}: existing={existing[:60]!r} parsed={note_text[:60]!r}")
            print(f"== {fname} / {name}")
            for k in ("action", "cost", "range", "area", "target", "duration", "text", "effect", "note"):
                v = item.get(k)
                print(f"   {k}: {v if v is None else repr(v[:110])}")
        if not DRY:
            txt = json.dumps(data, ensure_ascii=False, indent=2)
            if crlf:
                txt = txt.replace("\n", "\r\n")
            if trailing_nl:
                txt += "\r\n" if crlf else "\n"
            with io.open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(txt)
            print("WROTE", path)
    print("DRY RUN" if DRY else "WRITE DONE")


if __name__ == "__main__":
    main()
