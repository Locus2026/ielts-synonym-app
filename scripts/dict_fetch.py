# -*- coding: utf-8 -*-
"""词典补充层：调用有道公开词典接口，取 音标(uk/us) + 常用短语(phrs)。
用法: python dict_fetch.py words.json  (words.json 为字符串数组)
输出: data/dict_cache/<slug>.json 与 data/dict_all.json
"""
import os, sys, json, time, re, hashlib
import urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = r"F:\gaoqian\ielts-synonym-app"
CACHE = os.path.join(ROOT, "data", "dict_cache")
os.makedirs(CACHE, exist_ok=True)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def key_of(w):
    return hashlib.md5(w.encode("utf-8")).hexdigest()[:16]


def fetch_one(word):
    cp = os.path.join(CACHE, key_of(word) + ".json")
    if os.path.exists(cp):
        try:
            return json.load(open(cp, encoding="utf-8"))
        except Exception:
            pass
    url = "https://dict.youdao.com/jsonapi?q=" + urllib.parse.quote(word)
    out = {"word": word, "ukphone": "", "usphone": "", "phrs": [], "ok": False}
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            raw = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
            d = json.loads(raw)
            out["ok"] = True
            ec = d.get("ec", {}).get("word") or []
            if ec:
                out["ukphone"] = (ec[0].get("ukphone") or "").strip()
                out["usphone"] = (ec[0].get("usphone") or "").strip()
            elif d.get("simple", {}).get("word"):
                w0 = d["simple"]["word"][0]
                out["ukphone"] = (w0.get("ukphone") or "").strip()
                out["usphone"] = (w0.get("usphone") or "").strip()
            ph = d.get("phrs", {}).get("phrs") or []
            seen = set()
            for item in ph:
                p = item.get("phr") or {}
                hw = p.get("headword", {}).get("l", {}).get("i", "")
                if isinstance(hw, list):
                    hw = " ".join(str(x) for x in hw)
                trs = []
                for t in p.get("trs") or []:
                    li = t.get("tr", {}).get("l", {}).get("i", "")
                    if isinstance(li, list):
                        li = "；".join(str(x) for x in li)
                    if li:
                        trs.append(li)
                hw = re.sub(r"\s+", " ", str(hw)).strip()
                if hw and hw.lower() not in seen:
                    seen.add(hw.lower())
                    out["phrs"].append({"en": hw, "zh": "；".join(trs)})
            break
        except Exception as e:
            out["err"] = repr(e)[:100]
            time.sleep(1.2 * (attempt + 1))
    json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    return out


if __name__ == "__main__":
    words = json.load(open(sys.argv[1], encoding="utf-8"))
    words = list(dict.fromkeys(words))
    t0 = time.time()
    res = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        for i, r in enumerate(ex.map(fetch_one, words)):
            res.append(r)
            if (i + 1) % 50 == 0:
                print(f"{i+1}/{len(words)} {time.time()-t0:.0f}s", flush=True)
    json.dump(res, open(os.path.join(ROOT, "data", "dict_all.json"), "w", encoding="utf-8"), ensure_ascii=False)
    ok = sum(1 for r in res if r["ok"])
    hasphr = sum(1 for r in res if r["phrs"])
    hasipa = sum(1 for r in res if r["ukphone"] or r["usphone"])
    print(f"ok={ok}/{len(res)} ipa={hasipa} with_phrs={hasphr}")
