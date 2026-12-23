# -*- coding: utf-8 -*-
import json, re, sys
from collections import Counter
ROOT = r"F:/gaoqian/ielts-synonym-app"
rows = json.load(open(ROOT + r"\data\words_ch25.json", encoding="utf-8"))
D = json.load(open(ROOT + r"\data\ch25_dict.json", encoding="utf-8"))
pat = re.compile(r"^([a-z]+\.(?:/[a-z]+\.)? )?[\u4e00-\u9fff（(]")
bad = [r for r in rows if not pat.match(r["meaning"])]
print("rows:", len(rows), "bad-pattern:", len(bad))
for r in bad[:50]:
    print("  P", r["id"], r["word"], "|", r["meaning"][:60])

def cjk_chars(t):
    return set(re.findall(r"[\u4e00-\u9fff]", t))

sus = []
for r in rows:
    d = D.get(r["word"].lower())
    if not d or not d.get("m"):
        continue
    ours = cjk_chars(re.sub(r"^[a-z/.]+ ", "", r["meaning"]))
    if not ours:
        continue
    dm = cjk_chars(d["m"])
    if not (ours & dm):
        sus.append(r)
print("no-shared-char:", len(sus))
for r in sus[:120]:
    d = D[r["word"].lower()]
    print(f"  S {r['id']} {r['word']:24s} {r['meaning'][:40]} || {d['m'][:46]}")
# 无词典词条
nod = [r for r in rows if r["word"].lower() not in D]
print("not-in-dict:", len(nod))
for r in nod[:40]:
    print("  N", r["id"], r["word"], "|", r["meaning"][:40])
