# -*- coding: utf-8 -*-
"""为有道词典未收录 phrs 的词，用海词(dict.cn)的「词汇搭配」补齐常用搭配。"""
import json, re, os, time, urllib.request, urllib.parse
ROOT = r"F:/gaoqian/ielts-synonym-app"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"
outp = os.path.join(ROOT, "data", "dict_fallback.json")
res = json.load(open(outp, encoding="utf-8")) if os.path.exists(outp) else {}


def clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"\s+", " ", s).strip()


def fetch(word):
    url = "https://dict.cn/" + urllib.parse.quote(word)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    h = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
    i = h.find("词汇搭配")
    if i < 0:
        return []
    seg = h[i:]
    # 截到下一个 h3 或末尾
    j = seg.find("<h3", 10)
    if j > 0:
        seg = seg[:j]
    items = re.findall(r"<li>\s*<a[^>]*>(.*?)</a>(.*?)</li>", seg, re.S)
    out, seen = [], set()
    for en, zh in items:
        en = clean(en); zh = clean(zh)
        if en and en.lower() not in seen:
            seen.add(en.lower())
            out.append({"e": en, "z": zh})
    return out[:8]


words = [w for w in json.load(open(os.path.join(ROOT, "data", "ch1_wordlist.json"), encoding="utf-8"))]
dict_all = {d["word"]: d for d in json.load(open(os.path.join(ROOT, "data", "dict_all.json"), encoding="utf-8"))}
need = [w for w in words if not dict_all.get(w, {}).get("phrs")]
print("need fallback:", len(need))
for k, w in enumerate(need):
    if w in res:
        continue
    try:
        res[w] = fetch(w)
    except Exception as e:
        res[w] = []
        print("ERR", w, repr(e)[:60])
    if (k + 1) % 25 == 0:
        print(k + 1, "/", len(need), flush=True)
    time.sleep(0.25)
json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ok = sum(1 for w in need if res.get(w))
print("fallback ok:", ok, "/", len(need))
print("still empty sample:", [w for w in need if not res.get(w)][:30])
