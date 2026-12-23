# -*- coding: utf-8 -*-
"""清洗第2–5章词条 → data/words_ch25.json
输入: data/ch25_words.json (解析结果) + data/ch25_dict.json (有道词典校验)
输出: [{id, ch, g, word, meaning, page}]，并打印需人工复核的行
用法: python scripts/clean_ch25_v2.py
"""
import os, re, json, sys
from collections import Counter

ROOT = r"F:/gaoqian/ielts-synonym-app"
RAW = os.path.join(ROOT, "data", "ch25_words.json")
DICT = os.path.join(ROOT, "data", "ch25_dict.json")
OUT = os.path.join(ROOT, "data", "words_ch25.json")
CJK = "\u4e00-\u9fff"

try:
    from spellchecker import SpellChecker
    _SP = SpellChecker()
except Exception:
    _SP = None
SHORT = {"of", "to", "in", "on", "at", "by", "as", "an", "or", "if", "up", "no", "so", "be", "do", "go",
         "it", "is", "we", "he", "my", "me", "us", "am", "ad", "ex"}

# 人工核补（page, y）→ 词头；用于紫色印刷体 OCR 无法识别的词条
MANUAL_W = {
    (38, 374): "odd",
    (43, 1439): "fulfil",
    (48, 883): "adopt",
    (49, 1065): "bud",
    (60, 312): "flood",
    (61, 1381): "ritual",
    (67, 414): "marginalisation",
    (79, 1162): "adopt",
    (82, 996): "apt",
    (83, 1293): "bolt",
    (85, 897): "award",
    (102, 455): "fulfil",
    (107, 460): "luxury",
    (109, 1426): "odd",
    (113, 1186): "pump",
    (148, 1113): "flood",
    (158, 365): "live up to",
    (158, 720): "logo",
    (176, 887): "span",
    (158, 1023): "lump",
    (182, 628): "unsound",
    (185, 575): "wrap",
}
# 人工核补的释义（(ch, word) → 全文替换）
MANUAL_M = {
    (2, "generate"): "v. 产生，引起（generation n. 产生；一代人）",
    (2, "vary"): "v. 变化，改变（various adj. 各种各样的；variety n. 变化；variable n. 变量）",
    (3, "slug"): "n. 蛞蝓",
    (3, "marginalisation"): "n. 边缘化",
    (4, "telecommunication"): "n. 电讯，电信",
    (2, "derive"): "v. 源于",
    (3, "helium"): "n. 氦",
    (3, "cobalt"): "n. 钴",
}


# 原书行被 OCR 整行漏掉的词（page, 该行右栏释义 y）→ 词头；释义由相邻行“多出来的”右栏条目认领
MISSING_ANCHOR = {
    (30, 744): "goal",
    (36, 1261): "disrupt",
    (37, 430): "forbid",
    (38, 1158): "opportunity",
    (49, 684): "flora",
    (74, 1020): "consult",
    (76, 509): "abroad",
    (84, 1338): "assertion",
    (93, 506): "World Wide Fund for Nature",
    (101, 806): "fold",
    (101, 854): "unfold",
    (115, 1045): "PR (public relation)",
    (124, 1141): "undergo",
    (125, 370): "utility",
    (129, 1230): "morph",
    (133, 272): "facility",
    (135, 1102): "bill",
    (149, 848): "formula",
    (149, 954): "forum",
    (157, 1416): "limb",
    (159, 516): "mark out",
    (168, 932): "prop",
    (180, 927): "toilet",
    (181, 825): "tutorial",
}


# OCR 把单词拆开/粘连后的还原（ch, 原词小写）→ 正确拼写
REMAP = {
    (3, "rum our"): "rumour",
    (3, "custom is at ion"): "customisation",
    (3, "an esse"): "assault",
    (4, "cat ego rise"): "categorise",
    (5, "rum our"): "rumour",
    (5, "che que"): "cheque",
    (5, "col our fast"): "colourfast",
    (5, "hon our"): "honour",
    (5, "in box"): "inbox",
    (5, "local is at ion"): "localisation",
    (5, "para lyse"): "paralyse",
    (5, "wool len"): "woollen",
    (5, "Revenueand Customs"): "Revenue and Customs",
}

POS_OK = {"n", "v", "adj", "adv", "prep", "conj", "pron", "num", "int", "aux", "art", "vt", "vi", "abbr", "phr", "pl", "det"}
MARK_MAP = {"w": "v", "W": "v", "V": "v", "u": "v", "U": "v", "y": "adj", "ady": "adj", "adji": "adj", "adlj": "adj",
            "lv": "v", "lu": "v"}
MARK_POS = {"v": "v.", ".": "v.", '"': "v.", "。": "v."}
DICTMAP = {}


def valid_word(w):
    return bool(w) and bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9'\- ]*(\([A-Za-z ]+\))?", w))


def looks_phrase(w):
    toks = re.findall(r"[A-Za-z]+", w)
    if len(toks) < 2:
        return False
    for t in toks:
        tl = t.lower()
        if len(tl) == 1:
            continue
        if tl in SHORT or (_SP is not None and tl in _SP):
            continue
        return False
    return True


def manual_lookup(r):
    for (pg, ky), v in MANUAL_W.items():
        if pg == r["page"] and abs(r["y"] - ky) <= 2.5:
            return v
    return None


def pick_word(r):
    mw = manual_lookup(r)
    if mw:
        return mw, "manual"
    cands = []
    for k in ("word", "word_fix"):
        v = (r.get(k) or "").strip()
        if valid_word(v) and v not in cands:
            cands.append(v)
    for c in cands:
        if c.lower() in DICTMAP:
            return c, "dict"
    for c in cands:
        if looks_phrase(c):
            return c, "phrase"
    for c in cands:
        if re.fullmatch(r"[A-Za-z][A-Za-z'\- ]+", c) and len(c) >= 3:
            return c, "keep"
    return (cands[0] if cands else ""), "none"


# ---------------- 释义清洗 ----------------
ALIAS = {"ad": "adj", "adi": "adj", "adu": "adj", "adlj": "adj", "advy": "adv", "avy": "adv",
         "nl": "n", "n1": "n", "ni": "n", "lv": "v", "lu": "v", "v1": "v"}
POS_TOKEN = re.compile(r"^([A-Za-z]{1,6})\s*([\.。．])?\s*")


def split_lead(s):
    """拆出开头词性标记，返回 (kind, mark, rest)
    kind: 'pos'(已规范) / 'garble'(乱码标记，mark 为原样 key) / ''(无标记，rest 为原串)"""
    s = (s or "").lstrip()
    s = re.sub(r"^[^A-Za-z\u4e00-\u9fff（(]+", "", s)   # 去开头符号杂字（] · " 等）
    if not s:
        return "", "", ""
    m = POS_TOKEN.match(s)
    if not m:
        return "", "", s
    t1, dot = m.group(1), m.group(2)
    rest = s[m.end():]
    l1 = t1.lower()
    looks_marker = bool(dot) or bool(re.match(r"^[\u4e00-\u9fff（(]", rest)) or rest[:1] in "/&" \
        or bool(re.match(r"^[\"'\.。·…]+[\u4e00-\u9fff（(]", rest))
    if not looks_marker:
        return "", "", s
    if l1 in POS_OK:
        mc = re.match(r"^(?:[/&]|和)\s*([A-Za-z]{1,5})\s*[\.。]?\s*", rest)
        if mc:
            l2 = mc.group(1).lower()
            p2 = l2 if l2 in POS_OK else MARK_MAP.get(mc.group(1), MARK_MAP.get(l2, "v"))
            return "pos", f"{l1}./{p2}.", rest[mc.end():]
        return "pos", l1 + ".", rest
    if l1 in ALIAS:
        return "pos", ALIAS[l1] + ".", rest
    if t1 in MARK_MAP:
        return "pos", MARK_MAP[t1] + ".", rest
    return "garble", l1, rest


def dict_pos(word):
    dp = (DICTMAP.get(word.lower()) or {}).get("pos") or []
    return dp[0] if dp else ""


def clean_meaning(items, word, stats=None):
    items = [x for x in items if not re.fullmatch(r"[A-Za-z]+\s*(\.{2,}|…)\s*[A-Za-z]+", (x or "").strip())]
    s = " ".join(x.strip() for x in items if x and x.strip())
    if not s:
        return ""
    # 词性标记与英文/中文粘连：originaladj.最初的 / contributionn。贡献 / optionaln.可选择的
    s = re.sub(r"([a-z])(adj|adv|prep|conj|pron|vt|vi|abbr|n|v)([\.。])", r"\1 \2\3", s)
    s = re.sub(r"^([A-Za-z]{1,5})\.(lv|lu)\b\.?", r"\1./v.", s)
    s = re.sub(r"^([A-Za-z]{1,5})\.(u)\.", r"\1./v.", s)
    s = s.replace("v/n.", "v./n.").replace("n/v.", "n./v.")
    s = re.sub(r"^\s*ad\s+v\s*\.", "adv.", s)
    s = re.sub(r"^\s*ad\s+j\s*\.", "adj.", s)
    s = re.sub(r"\bl\s+v\s*\.", "lv.", s)
    kind, pos, rest = split_lead(s)
    if kind == "garble":
        if stats is not None:
            stats[pos] += 1
        p = MARK_POS.get(pos) or dict_pos(word) or ""
        pos = p if (not p or p.endswith(".")) else p + "."
    # 首个标记之后残留的乱码块 / 第二个词性标记
    for _ in range(4):
        if not rest or re.match(r"^[\u4e00-\u9fff（(0-9]", rest):
            break
        k2, p2, r2 = split_lead(rest)
        if k2 == "pos":
            base = [x for x in pos.rstrip(".").split("/") if x]
            nb = p2.rstrip(".").split("/")[0]
            if not pos:
                pos = p2
            elif nb and nb not in base:
                pos = "/".join([b + "." for b in base + [nb]])
            rest = r2
        elif k2 == "garble":
            if not pos:
                pp = MARK_POS.get(p2) or dict_pos(word)
                pos = pp if (not pp or pp.endswith(".")) else pp + "."
            rest = r2
        elif k2 == "" and p2 == "":
            if r2 and r2 != rest:
                rest = r2          # 只剥掉了开头符号
                continue
            mm = re.match(r"^[A-Za-z]{1,8}\s+(?=[A-Za-z]{1,5}[\.。\s]|[\u4e00-\u9fff（(])", rest)
            if mm:
                rest = rest[mm.end():]
                continue
            break
        else:
            break
    rest = re.sub(r"\s+", " ", rest).strip()
    rest = re.sub(r",\s*", "，", rest)
    rest = re.sub(r"\s*；\s*", "；", rest)
    rest = re.sub(r"\.{2,}", "…", rest)
    rest = re.sub(r"…{2,}", "……", rest)
    rest = re.sub(r"…\s*[·•]\s*", "…", rest)
    rest = re.sub(r"\s+([，；。、）])", r"\1", rest)
    rest = re.sub(r"（\s+", "（", rest)
    rest = rest.strip(" ，；;·.")
    out = (pos + (" " if pos and rest and re.match(r"[A-Za-z（(0-9]", rest) else "") + rest).strip()
    out = re.sub(r"^([a-z]+\.(?:/[a-z]+\.)?)(?=[\u4e00-\u9fff（(0-9])", r"\1 ", out)
    out = re.sub(r"^([a-z]+\.)\s*[。]\s*", r"\1 ", out)
    return out


def vote_marks(rows):
    votes = {}
    for r in rows:
        rights = list(r.get("rights") or [])
        if not rights:
            continue
        s = " ".join(rights).strip()
        marker = None
        m = re.match(r"^[^A-Za-z\u4e00-\u9fff（(]+", s)
        if m and m.group(0).strip():
            marker = m.group(0).strip()[0]
        else:
            kind, mk, _ = split_lead(s)
            if kind == "garble":
                marker = mk
        if not marker:
            continue
        w = r.get("word") or r.get("word_fix") or ""
        votes.setdefault(marker, Counter())[dict_pos(w)] += 1
    return votes



def split_far_rows(rows):
    """把偏移 >35px 的右栏条目从原行剥离；若对应 OCR 漏行，则还原成独立词条（MISSING_ANCHOR）"""
    extra = {}
    unmatched = []
    for r in rows:
        dys = r.get("dys")
        if not dys or not r.get("rights") or len(dys) != len(r["rights"]):
            continue
        keep, off = [], []
        for d, t in zip(dys, r["rights"]):
            if abs(d) > 35:
                off.append((r["y"] + d, t))
            else:
                keep.append(t)
        if not off:
            continue
        r["rights"] = keep
        r["dys"] = [d for d in dys if abs(d) <= 35]
        for y_abs, t in off:
            hit = None
            for (pg, ky), wd in MISSING_ANCHOR.items():
                if pg == r["page"] and abs(ky - y_abs) <= 7:
                    hit = (pg, ky)
                    break
            if hit:
                ps = extra.setdefault(hit, {"ch": r["ch"], "page": r["page"], "y": y_abs, "word": MISSING_ANCHOR[hit],
                                            "group": r["group"], "rights": [], "word_fix": None, "word_raw": "[restored]"})
                ps["rights"].append(t)
            else:
                unmatched.append((r["page"], round(y_abs, 1), t, r.get("word")))
    rows.extend(extra.values())
    rows.sort(key=lambda x: (x["page"], x["y"]))
    return unmatched

def main():
    global DICTMAP
    rows = json.load(open(RAW, encoding="utf-8"))
    DICTMAP = json.load(open(DICT, encoding="utf-8"))
    unmatched = split_far_rows(rows)
    print("far-right unmatched:", len(unmatched))
    for u in unmatched[:20]:
        print("  OFF", u)
    votes = vote_marks(rows)
    print("garble votes:", {k: dict(v.most_common(4)) for k, v in votes.items()})
    for k, c in votes.items():
        best = c.most_common(1)[0][0]
        if best:
            MARK_POS[k] = best
    print("MARK_POS:", MARK_POS)

    picks, review, stat = [], [], Counter()
    for r in rows:
        w, how = pick_word(r)
        stat[how] += 1
        picks.append((r, w, how))
        if not w or how in ("keep", "none"):
            review.append((r, w, how))

    out, seen, drop, gstats = [], {}, 0, Counter()
    for r, w, how in picks:
        if not w:
            drop += 1
            continue
        ch = r["ch"]
        w = REMAP.get((ch, w.lower()), w)
        if (ch, w.lower()) in MANUAL_M:
            meaning = MANUAL_M[(ch, w.lower())]
        else:
            rights = list(r.get("rights") or [])
            if not rights and r.get("rights_fix"):
                rights = list(r["rights_fix"])
            meaning = clean_meaning(rights, w, gstats)
        if not re.search(rf"[{CJK}]", meaning):
            review.append((r, w, "no-cn"))
        key = (ch, w.lower())
        if key in seen:
            continue
        seen[key] = 1
        out.append({"ch": ch, "g": r["group"], "word": w, "meaning": meaning, "page": r["page"]})
    cnt = Counter()
    for x in out:
        cnt[x["ch"]] += 1
        x["id"] = f"c{x['ch']}-{cnt[x['ch']]:03d}"
    out2 = [{"id": x["id"], "ch": x["ch"], "g": x["g"], "word": x["word"], "meaning": x["meaning"], "page": x["page"]}
            for x in out]
    json.dump(out2, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rows:", len(rows), "picked:", dict(stat), "dropped-empty:", drop, "final:", len(out2))
    print("garble used:", dict(gstats))
    print("by ch:", dict(sorted(Counter(x["ch"] for x in out2).items())))
    print("groups:", {ch: len({x["g"] for x in out2 if x["ch"] == ch}) for ch in (2, 3, 4, 5)})
    print("REVIEW:", len(review))
    for r, w, how in review[:80]:
        rr = list(r.get("rights") or [])
        if not rr and r.get("rights_fix"):
            rr = r["rights_fix"]
        print(f"  {how:8s} p{r['page']} y{r['y']} w={w!r} fix={r.get('word_fix')!r} | {' '.join(rr)[:30]}")


if __name__ == "__main__":
    main()
