# -*- coding: utf-8 -*-
"""合并 v1(第1章考点词 + 第6章替换对 + 词典补充) 与 v2(第2–5章核心词) → web/data.js"""
import json, os, time, re

ROOT = r"F:/gaoqian/ielts-synonym-app"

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
        for j in range(max(0, i - 12), i - 2):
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


def short_m(m, n=42):
    m = (m or "").strip()
    if len(m) <= n:
        return m
    cut = m[:n]
    k = max(cut.rfind("；"), cut.rfind("，"), cut.rfind(","))
    if k >= 12:
        cut = cut[:k]
    return cut + "…"


words = json.load(open(ROOT + r"\data\words_ch1.json", encoding="utf-8"))
dall = {d["word"]: d for d in json.load(open(ROOT + r"\data\dict_all.json", encoding="utf-8"))}
fb = json.load(open(ROOT + r"\data\dict_fallback.json", encoding="utf-8"))
pairs = json.load(open(ROOT + r"\data\ch6_pairs_clean.json", encoding="utf-8"))
ex_path = ROOT + r"\data\examples.json"
EX = json.load(open(ex_path, encoding="utf-8")) if os.path.exists(ex_path) else {}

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
        ph.append([p["en"], p["zh"]])
    if not ph:
        for p in (fb.get(w["word"]) or [])[:6]:
            ph.append([p["e"], p["z"]])
    if ph:
        n_phr += 1
    out_w.append({
        "id": w["id"], "w": w["word"], "ipa": ipa, "m": w["meaning"],
        "s": [despace(x) for x in w["synonyms"]], "t": w["tier"], "star": 1 if w["star"] else 0,
        "pg": w["page"] - 13, "ph": ph, "ch": 1,
        "ex": EX.get(w["word"].lower(), []),
    })

# ---------- 第2–5章 ----------
p25 = ROOT + r"\data\words_ch25.json"
d25p = ROOT + r"\data\ch25_dict.json"
ch25_n, ch25_ipa, ch25_ph, ch25_syn = 0, 0, 0, 0
groups = {}
if os.path.exists(p25):
    w25 = json.load(open(p25, encoding="utf-8"))
    d25 = json.load(open(d25p, encoding="utf-8"))
    for w in w25:
        d = d25.get(w["word"].lower(), {})
        ipa = (d.get("ipa") or "").strip()
        if ipa:
            ch25_ipa += 1
        syn = [despace(x) for x in (d.get("syn") or [])][:6]
        ph = [[e, z] for e, z in (d.get("ph") or [])][:4]
        if syn:
            ch25_syn += 1
        if ph:
            ch25_ph += 1
        g = w.get("g") or ""
        groups.setdefault(str(w["ch"]), [])
        if g and g not in groups[str(w["ch"])]:
            groups[str(w["ch"])].append(g)
        out_w.append({
            "id": w["id"], "w": w["word"], "ipa": ipa, "m": w["meaning"],
            "s": syn, "pg": w["page"] - 13, "ph": ph, "ch": w["ch"], "g": g,
            "ex": EX.get(w["word"].lower(), []),
        })
        ch25_n += 1

out_p = []
for p in pairs:
    out_p.append({
        "id": p["id"], "cam": p["cam"], "ty": p["paper_type"], "ts": p["test"],
        "qn": p["qnum"], "q": despace(p["question"]), "p": despace(p["passage"]), "an": 1 if p.get("antonym") else 0,
    })
out_p = [p for p in out_p if p["q"] and p["p"]]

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
            "ph": [[p["e"], p["z"]] for p in (v.get("ph") or [])][:4],
            "ex": EX.get(k, []),
        }

CHAP_NAMES = {
    1: "第1章 538考点词",
    2: "第2章 功能考点词",
    3: "第3章 分类核心词",
    4: "第4章 A类通用核心词",
    5: "第5章 G类通用词",
}
counts = {}
for w in out_w:
    counts[w["ch"]] = counts.get(w["ch"], 0) + 1
chapters = [{"id": c, "name": CHAP_NAMES[c], "n": counts.get(c, 0)} for c in (1, 2, 3, 4, 5) if counts.get(c)]

# ---- 义项级例句（真正多义词，按义项拆例句）----
SX = {}
sx2_path = ROOT + r"\data\sense_examples.json"
if os.path.exists(sx2_path):
    SX = json.load(open(sx2_path, encoding="utf-8"))
n_sense = 0
for w in out_w:
    se = SX.get(w["id"])
    if se:
        w["senses"] = se["senses"]
        w["exS"] = se["exS"]
        n_sense += 1

meta = {
    "built": time.strftime("%Y-%m-%d"),
    "wordCount": len(out_w), "ch1Count": counts.get(1, 0), "pairCount": len(out_p),
    "phrCover": n_phr,
    "tiers": {t: sum(1 for w in out_w if w.get("ch") == 1 and w.get("t") == t) for t in (1, 2, 3)},
    "antiCount": sum(1 for p in out_p if p["an"]),
    "extrasCount": len(extras),
    "exCover": sum(1 for w in out_w if w.get("ex")),
    "chapters": chapters,
    "groups": groups,
}
data = {"meta": meta, "words": out_w, "pairs": out_p, "extras": extras}
js = "window.__DATA__=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
open(ROOT + r"\web\data.js", "w", encoding="utf-8").write(js)
print("words", len(out_w), "ch1", counts.get(1), "ch25", ch25_n, "pairs", len(out_p), "phrCover", n_phr,
      "anti", meta["antiCount"], "size KB", round(len(js.encode("utf-8")) / 1024))
print("ch25 ipa:", ch25_ipa, "with syn:", ch25_syn, "with ph:", ch25_ph)
print("chapters:", chapters)
print("groups:", {k: len(v) for k, v in groups.items()})
print("extras:", len(extras), "multi-sense:", n_sense)
