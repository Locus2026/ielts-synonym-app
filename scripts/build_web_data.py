# -*- coding: utf-8 -*-
import json, os, time, re

ROOT = r"F:/gaoqian/ielts-synonym-app"

# ---------- 粘连英文词拆分（OCR 丢失空格，如 otherthan -> other than） ----------
try:
    from spellchecker import SpellChecker
    _SP = SpellChecker()
except Exception:
    _SP = None
_WORD_RE = re.compile(r"[A-Za-z]+")


def _split_one(tok):
    if _SP is None:
        return None
    tl = tok.lower()
    if len(tl) < 8 or tl in _SP:
        return None
    n = len(tl)
    dp = [None] * (n + 1)
    dp[0] = []
    for i in range(1, n + 1):
        for j in range(max(0, i - 12), i - 2):  # 单段长度 3..12
            if dp[j] is not None and tl[j:i] in _SP:
                dp[i] = dp[j] + [tok[j:i]]
                break
    if dp[n] and len(dp[n]) >= 2:
        return " ".join(dp[n])
    return None


def despace(s):
    if not s or _SP is None:
        return s
    def rep(m):
        t = m.group(0)
        sp = _split_one(t)
        return sp if sp else t
    return _WORD_RE.sub(rep, s)

words = json.load(open(ROOT + r"\data\words_ch1.json", encoding="utf-8"))
dall = {d["word"]: d for d in json.load(open(ROOT + r"\data\dict_all.json", encoding="utf-8"))}
fb = json.load(open(ROOT + r"\data\dict_fallback.json", encoding="utf-8"))
pairs = json.load(open(ROOT + r"\data\ch6_pairs_clean.json", encoding="utf-8"))

IPA_FIX = {
    "rely on": "rɪˈlaɪ ɒn",
    "rather than": "ˈrɑːðə ðæn",
    "prefer to": "prɪˈfɜː tuː",
    "in accordance with": "ɪn əˈkɔːdns wɪð",
    "out of the question": "aʊt əv ðə ˈkwestʃən",
    "plenty of": "ˈplenti əv",
    "refer to": "rɪˈfɜː tuː",
}

out_w = []
n_phr = 0
for w in words:
    d = dall.get(w["word"], {})
    ipa = (d.get("ukphone") or d.get("usphone") or "").strip()
    if not ipa and w["word"] in IPA_FIX:
        ipa = IPA_FIX[w["word"]]
    ph = []
    for p in (d.get("phrs") or [])[:8]:
        ph.append({"e": p["en"], "z": p["zh"]})
    if not ph:
        for p in (fb.get(w["word"]) or [])[:6]:
            ph.append({"e": p["e"], "z": p["z"]})
    if ph:
        n_phr += 1
    out_w.append({
        "id": w["id"], "w": w["word"], "ipa": ipa, "m": w["meaning"],
        "s": [despace(x) for x in w["synonyms"]], "t": w["tier"], "star": 1 if w["star"] else 0,
        "pg": w["page"] - 13, "ph": ph,
    })
out_p = []
for p in pairs:
    out_p.append({
        "id": p["id"], "cam": p["cam"], "ty": p["paper_type"], "ts": p["test"],
        "qn": p["qnum"], "q": despace(p["question"]), "p": despace(p["passage"]), "an": 1 if p.get("antonym") else 0,
    })
# 去掉可能的空串异常
out_p = [p for p in out_p if p["q"] and p["p"]]
# ---------- 同义替换词的词典补充 ----------
def short_m(m, n=42):
    """词典释义对常用词可能极长（like 有几百字），卡片只保留前 42 字并加省略号"""
    m = (m or "").strip()
    if len(m) <= n:
        return m
    cut = m[:n]
    k = max(cut.rfind("；"), cut.rfind("，"), cut.rfind(","))
    if k >= 12:
        cut = cut[:k]
    return cut + "…"

extras = {}
sx_path = ROOT + r"\data\syn_extras.json"
if os.path.exists(sx_path):
    sx = json.load(open(sx_path, encoding="utf-8"))
    for k, v in sx.items():
        if not v.get("m") and not v.get("ipa"):
            continue
        extras[k] = {
            "w": v.get("w") or k,
            "ipa": v.get("ipa") or "",
            "m": short_m(v.get("m") or ""),
            "syn": (v.get("syn") or [])[:8],
            "ph": (v.get("ph") or [])[:4],
        }

meta = {
    "built": time.strftime("%Y-%m-%d"),
    "wordCount": len(out_w), "pairCount": len(out_p),
    "phrCover": n_phr,
    "tiers": {t: sum(1 for w in out_w if w["t"] == t) for t in (1, 2, 3)},
    "antiCount": sum(1 for p in out_p if p["an"]),
    "extrasCount": len(extras),
}
data = {"meta": meta, "words": out_w, "pairs": out_p, "extras": extras}
js = "window.__DATA__=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
open(ROOT + r"\web\data.js", "w", encoding="utf-8").write(js)
print("words", len(out_w), "pairs", len(out_p), "phrCover", n_phr, "anti", meta["antiCount"], "size KB", round(len(js.encode("utf-8")) / 1024))
print("pairs qnum None:", [(p["id"], p["q"]) for p in out_p if not p["qn"]][:10])
print("extras:", len(extras), "with syn:", sum(1 for v in extras.values() if v["syn"]), "with ph:", sum(1 for v in extras.values() if v["ph"]))
