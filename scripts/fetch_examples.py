# -*- coding: utf-8 -*-
"""为全书词条抓取双语例句（有道词典 jsonapi 的 blng_sents_part.sentence-pair）
输出 data/examples.json = {word_lower: [[en, zh], ...]}（第1章最多2条，第2–5章1条）
用法: python scripts/fetch_examples.py
"""
import os, json, re, time, hashlib, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = r"F:\gaoqian\ielts-synonym-app"
CACHE = os.path.join(ROOT, "data", "ex_cache")
os.makedirs(CACHE, exist_ok=True)
OUT = os.path.join(ROOT, "data", "examples.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def key_of(w):
    return hashlib.md5(w.encode("utf-8")).hexdigest()[:16]


def clean(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def fetch_one(word, force=False):
    cp = os.path.join(CACHE, key_of(word) + ".json")
    if os.path.exists(cp) and not force:
        try:
            d0 = json.load(open(cp, encoding="utf-8"))
            if d0.get("ok") or d0.get("tries", 0) >= 3:
                return word, d0
        except Exception:
            pass
    url = "https://dict.youdao.com/jsonapi?q=" + urllib.parse.quote(word)
    out = {"w": word, "ok": False, "tries": 0, "ex": []}
    for attempt in range(3):
        out["tries"] = attempt + 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            raw = urllib.request.urlopen(req, timeout=14).read().decode("utf-8", "ignore")
            d = json.loads(raw)
            bp = d.get("blng_sents_part") or {}
            sp = bp.get("sentence-pair") or []
            cand = []
            for x in sp:
                en = clean(x.get("sentence") or x.get("sentence-eng") or "")
                zh = clean(x.get("sentence-translation") or "")
                if not en or not zh:
                    continue
                if len(en) < 8 or len(en) > 260 or len(zh) > 160:
                    continue
                if en.lower() in [c[0].lower() for c in cand]:
                    continue
                cand.append([en, zh])
            out["ex"] = cand
            out["ok"] = True
        except Exception as e:
            out["err"] = str(e)[:80]
            time.sleep(0.8 + attempt)
            continue
        try:
            json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
        except Exception:
            pass
        return word, out
    try:
        json.dump(out, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass
    return word, out


def pick(word, cand, ch):
    """优先含该词（或 5 字母词干）的句子；第1章取2条，其余1条"""
    wl = word.lower()
    stem = wl[:5] if len(wl) >= 6 else wl
    hit = [c for c in cand if wl in c[0].lower()]
    hit2 = hit or [c for c in cand if stem in c[0].lower()]
    order = hit2 + [c for c in cand if c not in hit2]
    # 同一组里优先 20–150 字符的短句
    order = sorted(order, key=lambda c: (0 if 20 <= len(c[0]) <= 150 else 1, len(c[0])))
    n = 2 if ch == 1 else 1
    return order[:n]


def main():
    s = open(os.path.join(ROOT, "web", "data.js"), encoding="utf-8").read()
    d = json.loads(s[s.index("{"):s.rindex("}") + 1])
    words = {}
    for w in d["words"]:
        k = w["w"].lower()
        if k not in words or (w.get("ch") == 1):
            words[k] = (w["w"], w.get("ch") or 1)
    print("unique words:", len(words), flush=True)
    t0 = time.time()
    res = {}
    done = 0
    prev = {}
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
        except Exception:
            prev = {}
    print("retry missing:", sum(1 for k in words if not prev.get(k)), flush=True)
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(fetch_one, k, not prev.get(k)) for k in words]
        for f in futs:
            k, rec = f.result()
            done += 1
            cand = rec.get("ex") or []
            orig, ch = words[k]
            res[k] = pick(orig, cand, ch)
            if done % 500 == 0:
                print(" ", done, round(time.time() - t0, 1), "s", flush=True)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    n1 = sum(1 for v in res.values() if v)
    n2 = sum(len(v) for v in res.values())
    print("words with examples:", n1, "/", len(res), "total sentences:", n2, "time", round(time.time() - t0, 1), "s")
    miss = [k for k, v in res.items() if not v]
    print("missing:", len(miss), miss[:40])


if __name__ == "__main__":
    main()
