# -*- coding: utf-8 -*-
"""解析第1章 538 考点词 v2：
底纹带检测 + 列x0聚类（按页自适应）→ 行锚点(左列词条) → 生成词条 JSON。
"""
import os, re, json
import numpy as np
import pymupdf

ROOT = r"F:\gaoqian\ielts-synonym-app"
PDF = r"C:\Users\叶\Downloads\考点词真经 剑19版（最终版）.pdf"
OCR_DIR = os.path.join(ROOT, "data", "ocr")
OUT = os.path.join(ROOT, "data", "ch1_words.json")
PAGES = list(range(14, 30))  # 1-based PDF pages 14..29

FURNITURE = [
    r"雅思阅读538考点词真经", r"^续表$", r"^考点词$", r"^常考中文词义$", r"雅思阅读真题考点对应",
    r"^第\s*[123]\s*类考点词", r"^第一章", r"^雅思阅读538考点词库", r"^雅思阅读\s*538\s*考点词$",
    r"^注[：:]", r"^定义[：:]", r"^背记[：:]", r"^要求[：:]", r"^说明[：:]", r"^最后重申",
    r"^本部分的单词都是必须背的", r"^阅读考试分数", r"^要完全领悟", r"^真题考点同义替换清单”", r"^\d{1,3}$",
]


def is_furniture(t):
    t = t.strip()
    if not t:
        return True
    for pat in FURNITURE:
        if re.search(pat, t):
            return True
    return False


def tint_runs(doc, pdf_page):
    page = doc[pdf_page - 1]
    pix = page.get_pixmap(dpi=200, alpha=False)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).astype(np.int16)
    h, w = a.shape[:2]
    strip = a[:, int(w * 0.10): int(w * 0.90), :]
    R, G, B = strip[:, :, 0], strip[:, :, 1], strip[:, :, 2]
    tint = ((R - G) > 4) & ((B - G) > 3) & (R > 195)
    frac = tint.mean(axis=1)
    on = frac > 0.35
    closed = on.copy()
    i = 0
    while i < h:
        if not on[i]:
            j = i
            while j < h and not on[j]:
                j += 1
            if i - 1 >= 0 and j < h and (j - i) <= 3:
                closed[i:j] = True
            i = j
        else:
            i += 1
    runs = []
    s = None
    for y, v in enumerate(closed):
        if v and s is None:
            s = y
        if not v and s is not None:
            if y - s >= 16:
                runs.append((s, y - 1))
            s = None
    if s is not None and h - s >= 16:
        runs.append((s, h - 1))
    return runs


def yc(it):
    return sum(p[1] for p in it["box"]) / 4.0


def y1(it):
    return max(p[1] for p in it["box"])


def x0(it):
    return min(p[0] for p in it["box"])


def join_cell(items, col):
    items = sorted(items, key=yc)
    out = ""
    for it in items:
        t = it["text"].strip()
        if not t:
            continue
        if not out:
            out = t
        else:
            if col == 1 and (ord(out[-1]) > 127 or ord(t[0]) > 127):
                out += t
            else:
                out += " " + t
    return re.sub(r"\s+", " ", out).strip()


def split_syns(s):
    parts = re.split(r"[,，;；/]+", s.strip())
    res = []
    for p in parts:
        p = p.strip(" 。、：:\"“”")
        if p:
            res.append(p)
    return res


def main():
    doc = pymupdf.open(PDF)
    entries, problems = [], []
    tier = 1
    page_rows = {}
    ALL_TIER_EVENTS = []
    for pg in PAGES:
        data = json.load(open(os.path.join(OCR_DIR, f"page_{pg:03d}.json"), encoding="utf-8"))
        h = data["h"]
        items = data["items"]
        hdr = [it for it in items if "常考中文词义" in it["text"]]
        header_bottom = max((y1(it) for it in hdr), default=0)
        clean = []
        for it in items:
            if yc(it) <= header_bottom + 4 or yc(it) >= h - 55:
                continue
            if is_furniture(it["text"]):
                continue
            clean.append(it)
        tier_events = []
        for it in items:
            m = re.search(r"第\s*([123])\s*类考点词", it["text"])
            if m and "共" in it["text"]:
                tier_events.append((yc(it), int(m.group(1))))
                ALL_TIER_EVENTS.append((pg, yc(it), int(m.group(1))))
        # 3-means on x0
        xs = np.array([x0(it) for it in clean], dtype=float)
        s = np.sort(xs)
        gaps = np.diff(s)
        cut_idx = np.argsort(gaps)[-2:]
        cuts = sorted([(s[i] + s[i + 1]) / 2 for i in cut_idx])
        centers = []
        for lo, hi in [(-1e9, cuts[0]), (cuts[0], cuts[1]), (cuts[1], 1e9)]:
            v = xs[(xs > lo) & (xs <= hi)]
            centers.append(float(np.median(v)) if len(v) else None)
        if any(c is None for c in centers):
            problems.append((pg, f"col_cluster_fail centers={centers}"))
            continue
        for _ in range(3):
            assign = [[], [], []]
            for it in clean:
                k = int(np.argmin([abs(x0(it) - c) for c in centers]))
                assign[k].append(x0(it))
            centers = [float(np.median(a)) if a else c for a, c in zip(assign, centers)]
        runs = tint_runs(doc, pg)
        LEFT = [it for it in clean if abs(x0(it) - centers[0]) <= 26]
        MID = [it for it in clean if abs(x0(it) - centers[1]) <= 28]
        RIGHT = [it for it in clean if abs(x0(it) - centers[2]) <= 28]
        ys_all = [yc(it) for it in LEFT + MID] + [r[0] for r in runs] + [r[1] for r in runs]
        table_top = min(ys_all) if ys_all else 0
        table_bot = max(ys_all) if ys_all else h
        anchors = []
        for it in LEFT:
            if any(abs(yc(it) - yc(m)) <= 32 for m in MID) or any(abs(yc(it) - yc(r)) <= 34 for r in RIGHT):
                anchors.append(it)
        anchors.sort(key=yc)
        merged = []
        for a in anchors:
            if merged and abs(yc(a) - yc(merged[-1])) <= 20:
                continue
            merged.append(a)
        anchors = merged
        rows = []
        for i, a in enumerate(anchors):
            ay = yc(a)
            top = bot = None
            for r0, r1 in runs:
                if r0 - 4 <= ay <= r1 + 4:
                    top, bot = r0, r1
                    break
            if top is None:
                prev_end = max([r[1] for r in runs if r[1] < ay], default=None)
                next_start = min([r[0] for r in runs if r[0] > ay], default=None)
                top = (prev_end + 1) if prev_end is not None else table_top - 20
                bot = (next_start - 1) if next_start is not None else table_bot + 20
                top = max(top, header_bottom + 4)
                bot = min(bot, h - 55)
            rows.append([top, bot, ay])
        out = []
        for i, (top, bot, ay) in enumerate(rows):
            t, b = top, bot
            # 同一带内多个锚点才按中点切
            if i > 0 and abs(rows[i - 1][0] - top) < 1 and abs(rows[i - 1][1] - bot) < 1:
                pm = (rows[i - 1][2] + ay) / 2
                t = max(t, pm)
            if i < len(rows) - 1 and abs(rows[i + 1][0] - top) < 1 and abs(rows[i + 1][1] - bot) < 1:
                nm = (ay + rows[i + 1][2]) / 2
                b = min(b, nm)
            out.append((t, b, ay))
        assigned_ids = set()
        orphans = []
        for t, b, ay in out:
            L = [it for it in LEFT if t <= yc(it) <= b]
            for it in LEFT + MID + RIGHT:
                if t <= yc(it) <= b:
                    assigned_ids.add(id(it))
            M = [it for it in LEFT[0:0] + MID if t <= yc(it) <= b]
            R = [it for it in RIGHT if t <= yc(it) <= b]
            res = []
            for it in sorted(R, key=yc):
                tx = it["text"].strip()
                if tx.startswith("*") or tx.startswith("＊"):
                    continue
                res.append(tx)
            syn_raw = " ".join(res)
            syns = split_syns(syn_raw)
            row = {
                "page": pg,
                "word": join_cell(L, 0),
                "meaning": join_cell(M, 1),
                "synonyms": syns,
                "syn_raw": syn_raw,
                "tier": None,
                "_y": ay,
            }
            if not L or not M or not syns:
                problems.append((pg, f"incomplete y={ay:.0f}: L={[i['text'] for i in L]} M={[i['text'] for i in M][:2]} R={[i['text'] for i in R][:4]}"))
            row["_pg"] = pg
            rows[out.index((t, b, ay))] = row
        for it in LEFT + MID + RIGHT:
            if id(it) not in assigned_ids:
                orphans.append(it)
        if orphans:
            problems.append((pg, "ORPHANS: " + " | ".join(f"{it['text'][:30]}@y{yc(it):.0f}/x{x0(it):.0f}" for it in sorted(orphans, key=yc))[:300]))
        entries.extend(rows)
        page_rows[pg] = len(rows)
    # 全局按 (page, y) 推进 tier
    entries.sort(key=lambda r: (r["_pg"], r["_y"]))
    ALL_TIER_EVENTS.sort()
    for e in entries:
        for tpg, ty, tv in ALL_TIER_EVENTS:
            if (tpg, ty) < (e["_pg"], e["_y"]):
                tier = tv
        e["tier"] = tier
        e.pop("_y", None)
        e.pop("_pg", None)
    FIX_WORD = {"1og": "log"}
    FIX_MEANING = {"interrupt": "v. 中断", "react": "v. 反应", "succumb": "v. 屈服", "view": "v. 看"}
    for e in entries:
        e["word"] = FIX_WORD.get(e["word"], e["word"])
        if not e["meaning"].strip() and e["word"] in FIX_MEANING:
            e["meaning"] = FIX_MEANING[e["word"]]
    for i, e in enumerate(entries):
        e["id"] = f"c1-{i+1:03d}"
        wr = e["word"].strip()
        e["star"] = wr.endswith("*") or wr.endswith("＊")
        e["word"] = wr.rstrip("*＊ ").strip()
    from collections import Counter
    dup = [k for k, v in Counter(e["word"].lower() for e in entries).items() if v > 1]
    invalid = [e for e in entries if not re.match(r"^[A-Za-z][A-Za-z' \-\.]*$", e["word"])]
    json.dump(entries, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("total rows:", len(entries), "expected 376")
    print("by tier:", Counter(e["tier"] for e in entries))
    print("page rows:", page_rows)
    print("dup words:", dup[:15], len(dup))
    print("invalid words:", [(e["page"], e["word"]) for e in invalid])
    print("star:", [e["word"] for e in entries if e["star"]])
    print("problems:", len(problems))
    for p in problems[:60]:
        print("  ", p)


if __name__ == "__main__":
    main()
