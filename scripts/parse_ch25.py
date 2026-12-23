# -*- coding: utf-8 -*-
"""解析第2–5章（PDF 30–185）两栏表：左栏 词[音标] ｜ 右栏 词性+释义 → data/ch25_words.json
- 左栏词头为锚点，右栏释义按单调对齐（DP）分配，兼容换行/括号补充说明
- 缺失或明显损坏的行用列裁剪重 OCR 修复
- 分组标题跨页继承（章内上一组延续到下一页）
"""
import os, re, json, sys

ROOT = r"F:\gaoqian\ielts-synonym-app"
PDF = r"C:\Users\叶\Downloads\考点词真经 剑19版（最终版）.pdf"
OCR_DIR = os.path.join(ROOT, "data", "ocr")
OUT = os.path.join(ROOT, "data", "ch25_words.json")
PAGES = list(range(30, 186))
CH_RANGES = [(30, 45, 2), (46, 77, 3), (78, 131, 4), (132, 185, 5)]
CJK = "\u4e00-\u9fff"
# 紫色印刷体/异体字 OCR 无法识别的手工核补（page, y）→ (word, meaning)
MANUAL = {
    (37, 960.8): ("loss", None),
    (39, 388.8): ("solution", None),
    (40, 1378.5): ("caution", None),
    (52, 1301.2): ("gut", None),
    (67, 1437.8): ("import", None),
    (69, 229.2): ("auction", None),
    (79, 900.0): ("addition", None),
    (80, 266.8): ("apply", None),
    (88, 215.5): ("autonomous", None),
    (122, 358.0): ("support", None),
    (144, 635.0): ("dot", None),
    (146, 730.2): ("environmentally-friendly", "adj. 环境友好的"),
    (158, 1073.0): ("luxury", "adj. 奢侈的 n. 奢侈品"),
    (169, 273.5): ("pupa", None),
    (172, 680.5): ("restore", None),
    (67, 758.2): ("oblige", "v. 迫使"),
    (130, 1197.8): ("rob", "v. 抢"),
    (139, 584.5): ("climb", "v. 爬"),
    (163, 478.0): ("one line", "一行"),
    (165, 1285.0): ("pelican", "n. 鹈鹕"),
    (172, 476.5): ("resemble", "v. 像"),
    (184, 1188.5): ("wink", "v. 眨眼"),
}
SHORT = {"of", "to", "in", "on", "at", "by", "as", "an", "or", "if", "up", "no", "so", "be", "do", "go",
         "it", "is", "we", "he", "my", "me", "us", "am", "ad", "ex"}


try:
    from spellchecker import SpellChecker
    _SP = SpellChecker()
except Exception:
    _SP = None


def _split_tok(tok):
    """把粘连英文串拆成词：accountof -> account of"""
    tl = tok.lower()
    n = len(tl)
    dp = [None] * (n + 1)
    dp[0] = []
    for i in range(1, n + 1):
        for j in range(max(0, i - 12), i - 1):
            seg = tl[j:i]
            if len(seg) < 2:
                continue
            ok = (len(seg) >= 3 and seg in _SP) or (len(seg) == 2 and seg in SHORT)
            if not ok:
                continue
            if dp[j] is not None:
                dp[i] = dp[j] + [tok[j:i]]
                break
    if dp[n] and len(dp[n]) >= 2:
        return " ".join(dp[n])
    return None


def split_glued(w):
    if _SP is None or not w:
        return w
    w = re.sub(r"\.{2,}", " ", w).strip()
    out = []
    for tok in w.split(" "):
        if "-" in tok:
            parts = []
            for seg in tok.split("-"):
                sl = seg.lower()
                if len(sl) >= 6 and sl not in _SP and re.fullmatch(r"[A-Za-z]+", seg):
                    seg = _split_tok(seg) or seg
                parts.append(seg)
            tok = "-".join(parts)
        else:
            tl = tok.lower()
            if len(tl) >= 5 and tl not in _SP and tok.islower() and re.fullmatch(r"[A-Za-z]+", tok):
                sp = _split_tok(tok)
                if sp:
                    tok = sp
        out.append(tok)
    return " ".join(out)


def word_ok(w):
    if _SP is None or not w:
        return True
    toks = re.findall(r"[A-Za-z]+", w)
    if not toks:
        return True
    for p in toks:
        pl = p.lower()
        if pl not in _SP and pl not in SHORT:
            return False
    return True


def chapter_of(pg):
    for a, b, ch in CH_RANGES:
        if a <= pg <= b:
            return ch
    return 0


def geom(it):
    xs = [p[0] for p in it["box"]]
    ys = [p[1] for p in it["box"]]
    return min(xs), max(xs), sum(ys) / 4.0, max(ys) - min(ys)


def tidy(s):
    return re.sub(r"\s+", " ", s or "").strip()


JUNK_RE = re.compile(r"第[一二三四五六七]章|★|^雅思真题.*(考点词|核心词)|^扫码|^雅思阅读538")


def is_junk(t):
    return bool(JUNK_RE.search(t))


def is_heading_text(t):
    if re.match(r"^Group\s*\d+$", t, re.I):
        return True
    if ("“" in t or "考点词" in t) and len(t) <= 24 and not re.search(r"\[", t):
        return True
    if re.fullmatch(rf"[{CJK}]{{2,8}}", t):
        return True
    return False


def clean_group(t):
    raw = t
    mq = re.search(r"[“\"]([^”\"]+)[”\"]", raw)
    if mq:
        g = mq.group(1).strip()
    else:
        g = raw.replace("考点词", "").strip()
        if "考点词" in raw:
            # 多行标题合并后可能带 OCR 残留字符（如 “重要性”天 → 重要性天）
            g = re.sub(r"[天考]$", "", g).strip()
    m = re.match(r"^Group\s*(\d+)$", g, re.I)
    if m:
        g = "Group " + m.group(1)
    return g


def is_meaning_like(t):
    """左栏里出现的释义（误分栏）：词性开头 / 括号补充"""
    if re.match(r"^[A-Za-z]{1,5}[\.。]\s*", t):
        return True
    if t.startswith("（") and re.search(rf"[{CJK}]", t):
        return True
    return False


def parse_word(raw):
    """从 'word [ipa]' 或 'word' 里取出英文词头（音标丢弃，后续用词典重建）"""
    t = raw.strip()
    m = re.match(r"^([A-Za-z][A-Za-z0-9'\-\.]*(?:\s+[A-Za-z][A-Za-z0-9'\-\.]*){0,3})\s*\[", t)
    if m:
        return m.group(1).strip().strip(".")
    # 带括号缩写的短语：PR (public relation) / Virtual Reality (VR) / full-length feature (film)
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9'\-]*(?:[- ]+[A-Za-z][A-Za-z0-9'\-]*)*\s*\([A-Za-z]+\)", t):
        return re.sub(r"\s+", " ", t).strip()
    if "[" in t:
        # 形如 "[ndap,e] dope"：OCR 把音标放前面、词在后
        tail = t.split("]", 1)[-1].strip()
        if tail and re.fullmatch(r"[A-Za-z][A-Za-z'\- ]+", tail):
            return tail.strip()
        return ""
    # '[' 被识别成 L / L. / l 的粘连：popularityL,pppju'laerati] / predate L.pri:'dert]
    m = re.match(r"^([A-Za-z][A-Za-z\-]+)\s*[Ll][.,']", t)
    if m:
        return m.group(1).strip()
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9'\-\.]*(?:\s+[A-Za-z][A-Za-z0-9'\-\.]*){0,3}", t):
        return t.strip(".")
    return ""


def ocr_region(eng, doc, pg, y0, y1, x0_, x1_, dpi=300):
    import numpy as np
    import pymupdf
    page = doc[pg - 1]
    sc = 72.0 / 200.0
    rect = pymupdf.Rect(x0_ * sc, (y0) * sc, x1_ * sc, (y1) * sc)
    pix = page.get_pixmap(dpi=dpi, clip=rect)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    res, _ = eng(img)
    if not res:
        return ""
    arr = []
    for box, txt, sc_ in res:
        yy = float(sum(p[1] for p in box) / 4.0)
        xx = float(min(p[0] for p in box))
        arr.append((yy, xx, str(txt).strip()))
    arr.sort()
    return tidy(" ".join(t for _, _, t in arr))


def assign_dp(anchors, rights):
    """单调对齐：第 i 个词条分得连续的一段右栏条目（0~4 条），代价为 |dy| 之和"""
    n, m = len(anchors), len(rights)
    if n == 0:
        return []
    INF = 1e18
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    bk = [[0] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(1, n + 1):
        ay = anchors[i - 1]["y"]
        for j in range(0, m + 1):
            best, bk_k = INF, 0
            for k in range(0, 5):
                if j - k < 0:
                    break
                prev = dp[i - 1][j - k]
                if prev >= INF:
                    continue
                c = 0.0
                for q in range(j - k, j):
                    dy = abs(rights[q]["y"] - ay)
                    c += 0.4 * dy + (60.0 if dy > 32 else 0.0)   # 错位超过约一行即重罚，避免“偷”邻行释义
                # 空手（k=0）给惩罚：只有在右侧条目确实不够时才容忍
                c += 60.0 if k == 0 else 0.0
                if k > 1:
                    c += 4.0 * (k - 1)  # 轻微抑制多吃
                if prev + c < best:
                    best, bk_k = prev + c, k
            dp[i][j] = best
            bk[i][j] = bk_k
    # 回溯
    res = [[] for _ in range(n)]
    j = m
    for i in range(n, 0, -1):
        k = bk[i][j]
        res[i - 1] = rights[j - k:j]
        j -= k
    return res


def main():
    doc = None
    eng = None
    rows, diag = [], []
    for pg in PAGES:
        f = os.path.join(OCR_DIR, f"page_{pg:03d}.json")
        if not os.path.exists(f):
            continue
        d = json.load(open(f, encoding="utf-8"))
        h = d["h"]
        ch = chapter_of(pg)
        lefts, rights = [], []
        for it in d["items"]:
            t = it["text"].strip()
            x0, x1, y, hh = geom(it)
            if not t:
                continue
            if y < 125:
                continue
            if is_junk(t):
                continue
            if re.fullmatch(r"\d{1,3}", t) and y > h - 140:
                continue
            if x0 < 480 and x1 > 540 and not (parse_word(t) or "[" in t or "(" in t):
                continue  # 跨栏说明段（词条式文本即使是长的也保留）
            if x0 >= 500:
                rights.append({"t": t, "y": y})
            else:
                lefts.append({"t": t, "y": y, "x": x0, "x1": x1, "h": hh})
        lefts.sort(key=lambda a: a["y"])
        rights.sort(key=lambda a: a["y"])
        anchors, heads, others = [], [], []
        for l in lefts:
            t = l["t"]
            if is_heading_text(t):
                heads.append(l)
            elif is_meaning_like(t):
                rights.append({"t": t, "y": l["y"]})   # 误分到左栏的释义归回右栏
            else:
                w = parse_word(t)
                if w or "[" in t:
                    l["word"] = w
                    anchors.append(l)
                else:
                    others.append(l)
        # 标题可能是两行（“重要性”+ 考点词）：同页竖直相邻(≤45px)的标题合并
        heads.sort(key=lambda a: a["y"])
        hclusters = []
        for hd in heads:
            if hclusters and abs(hd["y"] - hclusters[-1]["y"]) <= 45:
                hclusters[-1]["t"] += hd["t"]
            else:
                hclusters.append({"t": hd["t"], "y": hd["y"]})
        hclusters = [{"t": clean_group(h["t"]), "y": h["y"]} for h in hclusters]
        hclusters = [h for h in hclusters if h["t"]]
        rights.sort(key=lambda a: a["y"])
        # 删掉首个词条上方的右栏条目（页眉/章节标题块）
        if anchors:
            top = anchors[0]["y"] - 15
            rights = [r for r in rights if r["y"] >= top]
        assigned = assign_dp(anchors, rights)
        diag.append((pg, ch, len(anchors), len(rights), len(heads), len(others),
                     [x["t"] for x in heads][:6], [x["t"] for x in others][:4]))
        for a, rs in zip(anchors, assigned):
            grp = ""
            for hd in hclusters:
                if hd["y"] <= a["y"] + 10:
                    grp = hd["t"]
                else:
                    break
            rows.append({
                "ch": ch, "page": pg, "y": round(a["y"], 1),
                "word_raw": a["t"], "word": a["word"], "group": grp,
                "rights": [r["t"] for r in rs],
                "dys": [round(r["y"] - a["y"], 1) for r in rs],
            })
    # 分组跨页继承
    cur_g = {}
    for r in rows:
        ch = r["ch"]
        if r["group"]:
            cur_g[ch] = r["group"]
        else:
            r["group"] = cur_g.get(ch, "")
    # ---------- 修复：缺失/损坏行，列裁剪重 OCR ----------
    for r in rows:
        r["word"] = split_glued(r.get("word") or "")
    flagged = [r for r in rows if (not r["word"]) or (not word_ok(r["word"])) or (not r["rights"])]
    if flagged:
        import pymupdf
        from rapidocr_onnxruntime import RapidOCR
        doc = pymupdf.open(PDF)
        eng = RapidOCR()
        bypage = {}
        for r in rows:
            bypage.setdefault(r["page"], []).append(r)
        for v in bypage.values():
            v.sort(key=lambda r: r["y"])
        for r in flagged:
            lst = bypage[r["page"]]
            i = lst.index(r)
            y0 = (lst[i - 1]["y"] + r["y"]) / 2 if i > 0 else r["y"] - 28
            y1 = (lst[i + 1]["y"] + r["y"]) / 2 if i + 1 < len(lst) else r["y"] + 28
            if (not r["word"]) or (not word_ok(r["word"])):
                lt = ocr_region(eng, doc, r["page"], y0, y1, 120, 505)
                w2 = parse_word(lt)
                if w2:
                    r["word_fix"] = split_glued(w2)
            if not r["rights"]:
                rt = ocr_region(eng, doc, r["page"], y0, y1, 500, 1095)
                if rt:
                    r["rights_fix"] = [rt]
    # 手工核补
    for r in rows:
        k = (r["page"], r["y"])
        if k in MANUAL:
            w, m = MANUAL[k]
            r["word"] = w
            r["word_raw"] = r["word_raw"] + " [manual]"
            if m:
                r["rights_fix"] = [m]
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(diag, open(os.path.join(ROOT, "data", "ch25_diag.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("pages:", len(diag), "rows:", len(rows))
    empty_m = [r for r in rows if not r["rights"]]
    empty_w = [r for r in rows if not r["word"]]
    print("no meaning:", len(empty_m), " no word:", len(empty_w))
    print("repaired word:", sum(1 for r in rows if r.get("word_fix")), " repaired meaning:", sum(1 for r in rows if r.get("rights_fix")))
    left_bad = [r for r in rows if (not r["word"] or not word_ok(r["word"])) and not r.get("word_fix")]
    print("still bad word:", len(left_bad))
    for r in left_bad[:40]:
        print("  BW", r["page"], r["y"], "|", r["word_raw"][:40], "->", r.get("word_fix", ""), "|", "/".join(r["rights"])[:30])
    still_empty = [r for r in rows if not r["rights"] and not r.get("rights_fix")]
    print("still no meaning:", len(still_empty))
    for r in (still_empty)[:30]:
        print("  NM", r["page"], r["y"], "|", r["word_raw"][:44], "|", r.get("word_fix", ""))
    for r in empty_w[:25]:
        print("  NW", r["page"], r["y"], "|", r["word_raw"][:44], "|", " / ".join(r["rights"])[:40])
    far = [(r, max((abs(d) for d in r.get("dys", [])), default=0)) for r in rows]
    far = sorted([x for x in far if x[1] > 32], key=lambda x: -x[1])
    print("far-assigned(>32px):", len(far))
    for r, d in far[:25]:
        print("  FAR", r["page"], r["y"], "dy", d, "|", (r["word"] or r.get("word_fix", ""))[:24], "|", " / ".join(r["rights"])[:34])
    from collections import Counter
    print("by ch:", dict(sorted(Counter(r["ch"] for r in rows).items())))
    print("groups:", {ch: len({r["group"] for r in rows if r["ch"] == ch}) for ch in (2, 3, 4, 5)})


if __name__ == "__main__":
    main()
