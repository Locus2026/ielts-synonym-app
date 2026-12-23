# -*- coding: utf-8 -*-
"""第6章清洗：1) 拆分 OCR 粘连词；2) 剔除明显乱码行（多词不可识别）。输出 ch6_pairs_clean.json"""
import json, re, os
from spellchecker import SpellChecker

ROOT = r"F:/gaoqian/ielts-synonym-app"
SP = SpellChecker()
WORD_RE = re.compile(r"[A-Za-z]+")


def _split_one(tok):
    tl = tok.lower()
    if len(tl) < 8 or tl in SP:
        return None
    n = len(tl)
    dp = [None] * (n + 1)
    dp[0] = []
    for i in range(1, n + 1):
        for j in range(max(0, i - 12), i - 2):
            if dp[j] is not None and tl[j:i] in SP:
                dp[i] = dp[j] + [tok[j:i]]
                break
    if dp[n] and len(dp[n]) >= 2:
        return " ".join(dp[n])
    return None


def despace(s):
    if not s:
        return s
    def rep(m):
        t = m.group(0)
        return _split_one(t) or t
    return WORD_RE.sub(rep, s)


def unk(txt):
    toks = [t.lower() for t in WORD_RE.findall(txt)]
    return [t for t in toks if len(t) >= 2 and t not in SP and not t.endswith(('s', 'd'))]


DROP_IDS = {
    "p-0483", "p-1080", "p-2269", "p-2484", "p-2488", "p-2647", "p-3036", "p-3195",
    "p-3654", "p-3697", "p-3711", "p-3743", "p-3836", "p-3897", "p-3915", "p-4259",
}

SALVAGE = {
    "p-1615": ("learn Silbo", "Silbo Gomero has been taught"),
    "p-3692": ("a club featured in a TV programme about the sport", "set up a website for the game"),
}


def main():
    ps = json.load(open(os.path.join(ROOT, "data", "ch6_pairs.json"), encoding="utf-8"))
    for p in ps:
        if p["id"] in SALVAGE:
            p["question"], p["passage"] = SALVAGE[p["id"]]
    kept, dropped = [], []
    for p in ps:
        p["question"] = despace(p["question"])
        p["passage"] = despace(p["passage"])
        p["question"] = re.sub(r"^\d{1,2}[&、]\s*", "", p["question"])
        if p["id"] in DROP_IDS:
            dropped.append((p["id"], p["question"], p["passage"], [], [])); continue
        uq, up = unk(p["question"]), unk(p["passage"])
        if p["id"] in SALVAGE:
            kept.append(p); continue
        if len(uq) >= 2 or len(up) >= 2:
            dropped.append((p["id"], p["question"], p["passage"], uq[:3], up[:3]))
        else:
            kept.append(p)
    json.dump(kept, open(os.path.join(ROOT, "data", "ch6_pairs_clean.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("kept", len(kept), "dropped", len(dropped))
    for d in dropped:
        print("  DROP", d[0], "|", d[1][:50], "|", d[2][:50], d[3], d[4])


if __name__ == "__main__":
    main()
