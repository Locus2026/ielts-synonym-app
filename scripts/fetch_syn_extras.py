# -*- coding: utf-8 -*-
"""为第1章词条的同义替换词（不在538词库内的）补充词典信息：音标、释义、同近义词、常用短语。
输出 data/syn_extras.json = {word: {ipa, m, syn, ph}}
"""
import os, json, re, time, hashlib, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = r"F:\gaoqian\ielts-synonym-app"
CACHE = os.path.join(ROOT, "data", "syn_cache")
os.makedirs(CACHE, exist_ok=True)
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
            return json.load(open(cp, encoding="utf-8"))
        except Exception:
            pass
    url = "https://dict.youdao.com/jsonapi?q=" + urllib.parse.quote(word)
    out = {"word": word, "ipa": "", "m": "", "syn": [], "ph": [], "ok": False}
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            raw = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
            d = json.loads(raw)
            out["ok"] = True
            ec = (d.get("ec", {}).get("word") or [])
            if ec:
                out["ipa"] = (ec[0].get("ukphone") or ec[0].get("usphone") or "").strip()
                ms = []
                for t in ec[0].get("trs") or []:
                    trs = t.get("tr") if isinstance(t, dict) else None
                    if isinstance(trs, dict):
                        trs = [trs]
                    for tr in (trs or []):
                        li = txt(((tr or {}).get("l", {}) or {}).get("i", ""))
                        for part in re.split(r"[；;\n]", li):
                            part = re.sub(r"\s+", " ", part).strip()
                            if part and part not in ms:
                                ms.append(part)
                out["m"] = "；".join(ms)
            if not out["m"]:
                # 备用：web_trans
                wt = d.get("web_trans", {}).get("web-translation") or []
                ms = []
                for item in wt[:2]:
                    for tr in item.get("trans") or []:
                        v = tr.get("value")
                        if v and v not in ms:
                            ms.append(v)
                out["m"] = "；".join(ms[:2])
            # 同近义词
            syns = []
            for s in (d.get("syno", {}) or {}).get("synos") or []:
                ws = ((s.get("syno") or {}).get("ws") or [])
                for x in ws:
                    wd = (x.get("w") or "").strip()
                    if wd and wd.lower() != word.lower() and wd.lower() not in [y.lower() for y in syns]:
                        syns.append(wd)
            out["syn"] = syns[:10]
            # 常用短语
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
                    out["ph"].append({"e": hw, "z": "；".join(trs)})
            out["ph"] = out["ph"][:5]
            break
        except Exception as e:
            out["err"] = repr(e)[:100]
            time.sleep(1.2 * (attempt + 1))
    json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def main():
    words = json.load(open(os.path.join(ROOT, "data", "words_ch1.json"), encoding="utf-8"))
    bank = {w["word"].lower() for w in words}
    syns = []
    seen = set()
    for w in words:
        for s in w["synonyms"]:
            s = s.strip()
            if s and s.lower() not in bank and s.lower() not in seen:
                seen.add(s.lower())
                syns.append(s)
    print("missing synonyms:", len(syns), flush=True)
    t0 = time.time()
    res = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        for i, r in enumerate(ex.map(fetch_one, syns)):
            if r.get("ok"):
                res[r["word"].lower()] = {"ipa": r["ipa"], "m": r["m"], "syn": r["syn"], "ph": r["ph"], "w": r["word"]}
            if (i + 1) % 50 == 0:
                print(f"{i+1}/{len(syns)} {time.time()-t0:.0f}s", flush=True)
    json.dump(res, open(os.path.join(ROOT, "data", "syn_extras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for v in res.values() if v["m"])
    print("fetched:", len(res), "with meaning:", ok, "with ipa:", sum(1 for v in res.values() if v["ipa"]),
          "with syn:", sum(1 for v in res.values() if v["syn"]), "with ph:", sum(1 for v in res.values() if v["ph"]))


if __name__ == "__main__":
    main()
