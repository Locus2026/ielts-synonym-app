# -*- coding: utf-8 -*-
import json, re
ROOT = r"F:/gaoqian/ielts-synonym-app"
es = json.load(open(ROOT + r"\data\ch1_words.json", encoding="utf-8"))

WORD_FIX = {"ppo": "odd", "fulfll": "fulfil"}
SYN_FIX = {"ft": "fit", "peol": "load", "ppo": "odd", "fulfll": "fulfil"}


def clean_meaning(m):
    m = m.strip()
    m = re.sub(r'^["“”\'‘’\.。·]+', "", m).strip()
    m = re.sub(r"^[Ww]\s*(?=[\u4e00-\u9fff])", "v.", m)
    m = re.sub(r"^[Vv][Ww]\s*(?=[\u4e00-\u9fff])", "v.", m)
    m = re.sub(r"^[Vv]\s+(?=[\u4e00-\u9fff])", "v.", m)
    m = re.sub(r"^[Vv](?=[\u4e00-\u9fff])", "v.", m)
    m = re.sub(r"^V\.", "v.", m)
    m = m.replace("…··", "……").replace("···", "……").replace("··", "……")
    m = re.sub(r"\s+", " ", m).strip()
    return m


out = []
for e in es:
    w = WORD_FIX.get(e["word"], e["word"])
    syns = []
    seen = set()
    for s in e["synonyms"]:
        s = SYN_FIX.get(s.lower(), s).strip()
        if not s:
            continue
        k = s.lower()
        if k in seen:
            continue
        seen.add(k)
        syns.append(s)
    out.append({
        "id": e["id"], "word": w, "meaning": clean_meaning(e["meaning"]),
        "synonyms": syns, "tier": e["tier"], "star": e["star"], "page": e["page"],
    })
json.dump(out, open(ROOT + r"\data\words_ch1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("words:", len(out), "syn total:", sum(len(x["synonyms"]) for x in out), "unique syn:", len({s.lower() for x in out for s in x["synonyms"]}))
bad = [x for x in out if not x["meaning"] or not x["synonyms"] or not re.fullmatch(r"[A-Za-z][A-Za-z' \-.]*", x["word"])]
print("bad:", bad[:5], len(bad))
lead = [x["meaning"][:10] for x in out if not re.match(r"^[a-zA-Z\u4e00-\u9fff]", x["meaning"])]
print("odd leading:", lead[:10])
words = sorted({x["word"] for x in out})
json.dump(words, open(ROOT + r"\data\ch1_wordlist.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(words))
