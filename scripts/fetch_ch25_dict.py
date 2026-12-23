# -*- coding: utf-8 -*-
"""第2–5章词条：有道词典补音标、词性、同近义词、常用短语 → data/ch25_dict.json
用法: python scripts/fetch_ch25_dict.py
"""
import os, json, re, time, hashlib, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = r"F:\gaoqian\ielts-synonym-app"
CACHE = os.path.join(ROOT, "data", "dict25_cache_v3")
os.makedirs(CACHE, exist_ok=True)
OUT = os.path.join(ROOT, "data", "ch25_dict.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def key_of(w):
    return hashlib.md5(w.encode("utf-8")).hexdigest()[:16]


def txt(x):
    if isinstance(x, list):
        return "；".join(str(i) for i in x if i)
    return str(x or "")


def fetch_one(word):
    cp = os.path.join(CACHE, key_of(word) + ".json")
    if os.path.exists(cp):
        try:
            d0 = json.load(open(cp, encoding="utf-8"))
            if d0.get("ok") or d0.get("tries", 0) >= 3:
                return d0
        except Exception:
            pass
    url = "https://dict.youdao.com/jsonapi?q=" + urllib.parse.quote(word)
    out = {"w": word, "ipa": "", "pos": [], "m": "", "syn": [], "ph": [], "ok": False, "tries": 0, "v": 3}
    for attempt in range(3):
        out["tries"] = attempt + 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            raw = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
            d = json.loads(raw)
            out["ok"] = True
            ec = (d.get("ec", {}).get("word") or [])
            if ec:
                out["ipa"] = (ec[0].get("ukphone") or ec[0].get("usphone") or "").strip()
                pos = []
                for t in ec[0].get("trs") or []:
                    trs = t.get("tr") if isinstance(t, dict) else None
                    if isinstance(trs, dict):
                        trs = [trs]
                    for tr in (trs or []):
                        li = txt(((tr or {}).get("l", {}) or {}).get("i", ""))
                        m = re.match(r"^\s*([a-z]+\.)", li)
                        if m and m.group(1) not in pos:
                            pos.append(m.group(1))
                out["pos"] = pos[:5]
                ms = []
                for t in ec[0].get("trs") or []:
                    trs = t.get("tr") if isinstance(t, dict) else None
                    if isinstance(trs, dict):
                        trs = [trs]
                    for tr in (trs or []):
                        li = txt(((tr or {}).get("l", {}) or {}).get("i", ""))
                        if li and li not in ms:
                            ms.append(li)
                out["m"] = " ".join(ms)[:400]
            syns = []
            for s in (d.get("syno", {}) or {}).get("synos") or []:
                for x in ((s.get("syno") or {}).get("ws") or []):
                    wd = (x.get("w") or "").strip()
                    if wd and wd.lower() != word.lower() and wd.lower() not in [y.lower() for y in syns]:
                        syns.append(wd)
            out["syn"] = syns[:8]
            seen = set()
            for item in (d.get("phrs", {}) or {}).get("phrs") or []:
                p = item.get("phr") or {}
                hw = txt((p.get("headword", {}) or {}).get("l", {}).get("i", ""))
                hw = re.sub(r"\s+", " ", hw).strip()
                trs = []
                for t in p.get("trs") or []:
                    li = txt((t.get("tr", {}) or {}).get("l", {}).get("i", ""))
                    if li:
                        trs.append(li)
                if hw and hw.lower() not in seen:
                    seen.add(hw.lower())
                    out["ph"].append([hw, "；".join(trs)])
            out["ph"] = out["ph"][:5]
            break
        except Exception as e:
            out["err"] = repr(e)[:100]
            time.sleep(1.5 * (attempt + 1))
    json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def main():
    rows = json.load(open(os.path.join(ROOT, "data", "ch25_words.json"), encoding="utf-8"))
    words = []
    seen = set()
    for r in rows:
        for k in ("word", "word_fix"):
            v = (r.get(k) or "").strip()
            if v and v.lower() not in seen:
                seen.add(v.lower())
                words.append(v)
    # 已清洗词表里的词也补抓（含人工还原的词头）
    wl_path = os.path.join(ROOT, "data", "words_ch25.json")
    if os.path.exists(wl_path):
        for r in json.load(open(wl_path, encoding="utf-8")):
            v = (r.get("word") or "").strip()
            if v and v.lower() not in seen:
                seen.add(v.lower())
                words.append(v)
    print("to fetch:", len(words), flush=True)
    t0 = time.time()
    res = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        for i, r in enumerate(ex.map(fetch_one, words)):
            if r.get("ok"):
                res[r["w"].lower()] = {"w": r["w"], "ipa": r["ipa"], "pos": r["pos"], "m": r["m"], "syn": r["syn"], "ph": r["ph"]}
            if (i + 1) % 200 == 0:
                print(f"{i+1}/{len(words)} {time.time()-t0:.0f}s", flush=True)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("ok:", len(res), "/", len(words), "with ipa:", sum(1 for v in res.values() if v["ipa"]),
          "with syn:", sum(1 for v in res.values() if v["syn"]), "with ph:", sum(1 for v in res.values() if v["ph"]),
          f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
