# -*- coding: utf-8 -*-
"""合并所有章的义项例句数据 → data/sense_examples.json（按词条 id 键）。
用法: python scripts/merge_sense_examples.py
"""
import json, os, sys, glob

ROOT = r"F:\gaoqian\ielts-synonym-app"
sys.path.insert(0, os.path.join(ROOT, "data"))

merged = {}
files = sorted(glob.glob(os.path.join(ROOT, "data", "sense_examples_ch*.py")))
for fp in files:
    mod = os.path.splitext(os.path.basename(fp))[0]
    ns = {}
    exec(open(fp, encoding="utf-8").read(), ns)
    se = ns.get("SENSE_EX") or {}
    # 键冲突检测
    dup = set(merged) & set(se)
    if dup:
        print("!! 重复 id:", sorted(dup))
    merged.update(se)
    print(os.path.basename(fp), "->", len(se), "条")

# 校验 id 有效性 + 义项/例句对齐
s = open(os.path.join(ROOT, "web", "data.js"), encoding="utf-8").read()
d = json.loads(s[s.index("{"):s.rindex("}") + 1])
byid = {w["id"]: w for w in d["words"]}
bad = [k for k in merged if k not in byid]
mis = [k for k, v in merged.items() if len(v["senses"]) != len(v["exS"])]
print("无效 id:", bad)
print("义项/例句错位:", mis)

out = os.path.join(ROOT, "data", "sense_examples.json")
json.dump(merged, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
tot_senses = sum(len(v["exS"]) for v in merged.values())
print("合计词条:", len(merged), "义项/例句总数:", tot_senses, "→", os.path.basename(out))
