# -*- coding: utf-8 -*-
"""解析第6章 同义替换清单：底纹带分行 → 题目/原文配对；题号按锚点中点归属；记录 真题/Test。"""
import os, re, json
import numpy as np
import pymupdf

ROOT = r"F:\gaoqian\ielts-synonym-app"
PDF = r"C:\Users\叶\Downloads\考点词真经 剑19版（最终版）.pdf"
OCR_DIR = os.path.join(ROOT, "data", "ocr")
OUT = os.path.join(ROOT, "data", "ch6_pairs.json")
PAGES = list(range(186, 365))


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


def x0(it):
    return min(p[0] for p in it["box"])


def x1(it):
    return max(p[0] for p in it["box"])


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*([,;:，；])\s*", r"\1", s)
    return s


RE_HEAD = re.compile(r"(剑桥雅思真题|雅思真题考点同义替换清单|^第六章|^续表$|^题号$|^题目$|^原文$)")


def main():
    doc = pymupdf.open(PDF)
    rows = []
    anchors = []
    events = []  # (page, y, kind, payload)
    problems = []
    for pg in PAGES:
        data = json.load(open(os.path.join(OCR_DIR, f"page_{pg:03d}.json"), encoding="utf-8"))
        h, w = data["h"], data["w"]
        body = []
        for it in data["items"]:
            t = it["text"].strip()
            y = yc(it)
            if y < 120 or y > h - 40:
                continue
            if re.match(r"^[Tt]est\s*[0-9A-Da-d]?\s*$", t) and x0(it) > 380:
                events.append((pg, y, "test", t))
                continue
            if re.search(r"剑桥雅思真题.*[AG]类", t):
                events.append((pg, y, "book", t))
                continue
            if re.search(r"第六章|雅思真题考点同义替换清单|^续表$|^题号$|^题目$|^原文$", t):
                continue
            if re.match(r"^\d{1,3}$", t) and x0(it) > 480 and y > h - 130:
                continue
            body.append(it)
        # 分类
        nums, mids, rights = [], [], []
        for it in body:
            t = it["text"].strip()
            x = x0(it)
            if re.fullmatch(r"\d{1,2}", t) and x < 300:
                nums.append(it)
            elif x < 490:
                mids.append(it)
            else:
                rights.append(it)
        # 底纹带
        runs = tint_runs(doc, pg)
        bands = [(a, b) for a, b in runs]
        for k in range(len(runs) - 1):
            g0, g1 = runs[k][1] + 1, runs[k + 1][0] - 1
            if 12 <= g1 - g0 <= 520:
                bands.append((g0, g1))
        # 领先/尾随带
        first_item_y = min([yc(it) for it in body], default=None)
        last_item_y = max([yc(it) for it in body], default=None)
        if runs and first_item_y is not None and first_item_y < runs[0][0] - 8:
            bands.append((max(180, first_item_y - 25), runs[0][0] - 1))
        if runs and last_item_y is not None and last_item_y > runs[-1][1] + 8:
            bands.append((runs[-1][1] + 1, min(h - 40, last_item_y + 25)))
        # 去重：leading/trailing 带若与已有重叠则丢弃
        bands.sort()
        mb = []
        for a, b in bands:
            if mb and a <= mb[-1][1]:
                continue
            mb.append((a, b))
        bands = mb
        # 题号锚点
        for it in nums:
            anchors.append({"page": pg, "y": yc(it), "num": int(it["text"].strip())})
        # 行：每带内 题目 & 原文
        for a, b in bands:
            mm = sorted([it for it in mids if a - 4 <= yc(it) <= b + 4], key=yc)
            rr = sorted([it for it in rights if a - 4 <= yc(it) <= b + 4], key=yc)
            if not mm and not rr:
                continue
            rep = False
            if not mm or not rr:
                rep = True
                problems.append((pg, f"band {a}-{b} mid={len(mm)} right={len(rr)}: {[i['text'][:30] for i in mm+rr][:6]}"))
            mid_txt = tidy(" ".join(it["text"] for it in mm))
            anti = False
            rt = []
            for it in rr:
                t = it["text"].strip()
                if t in ("反",):
                    anti = True
                    continue
                if t.endswith("反") and len(t) > 1:
                    anti = True
                    t = t[:-1].strip()
                rt.append(t)
            right_txt = tidy(" ".join(rt))
            row = {"page": pg, "y": (a + b) / 2, "question": mid_txt, "passage": right_txt, "antonym": anti, "band": [a, b], "_rep": rep}
            rows.append(row)
            if rep:
                REPAIRS.append(row)
    # ---------- 题号归属 ----------
    rows.sort(key=lambda r: (r["page"], r["y"]))
    anchors.sort(key=lambda x: (x["page"], x["y"]))
    # 建立边界：对每行找前后锚点
    import bisect
    akey = [(a["page"], a["y"]) for a in anchors]
    for r in rows:
        idx = bisect.bisect_left(akey, (r["page"], r["y"]))
        prev = anchors[idx - 1] if idx - 1 >= 0 else None
        nxt = anchors[idx] if idx < len(anchors) else None
        # 若 next 在同一页且行的 y 已经越过两者中点 → 归 next
        if nxt is not None and prev is not None and nxt["page"] == r["page"] and prev["page"] == r["page"]:
            midy = (prev["y"] + nxt["y"]) / 2
            r["qnum"] = nxt["num"] if r["y"] > midy else prev["num"]
        elif nxt is not None and (prev is None or nxt["page"] == r["page"]):
            r["qnum"] = nxt["num"]
        elif prev is not None:
            r["qnum"] = prev["num"]
        else:
            r["qnum"] = None
    # ---------- 事件归属 ----------
    events.sort(key=lambda e: (e[0], e[1]))
    evkey = [(e[0], e[1]) for e in events]
    for r in rows:
        i = bisect.bisect_right(evkey, (r["page"], r["y"])) - 1
        ctx = {"kind": None, "text": None, "cam": None, "type": None, "test": None}
        if i >= 0:
            ctx["text"] = events[i][3]
            ctx["kind"] = events[i][2]
        # 取最近的 book 事件与 test 事件
        for j in range(i, -1, -1):
            if events[j][2] == "book" and ctx["cam"] is None:
                m = re.search(r"真题\s*(\d+).*?([AG])类", events[j][3])
                if m:
                    ctx["cam"] = int(m.group(1))
                    ctx["type"] = m.group(2)
                if ctx["cam"] is not None and ctx.get("test") is not None:
                    break
            if events[j][2] == "test" and ctx["test"] is None:
                ctx["test"] = events[j][3]
            if ctx["cam"] is not None and ctx["test"] is not None:
                break
        r["cam"], r["paper_type"], r["test"] = ctx["cam"], ctx["type"], ctx["test"]
    # Test 名称规范化：Test A / Test 1；'test' 占位按序列推断
    for r in rows:
        t = r.get("test")
        if not t:
            continue
        m = re.match(r"^[Tt]est\s*([0-9A-Da-d])?\s*$", t.strip())
        if m and m.group(1):
            suf = m.group(1).upper()
            r["test"] = f"Test {suf}"
        else:
            r["test"] = "Test ?"
    # 修复占位 Test ?：同一 (cam,type) 下按出现顺序补齐
    from collections import defaultdict
    grp = defaultdict(list)
    for r in rows:
        if r.get("test") == "Test ?":
            grp[(r["cam"], r["paper_type"])].append(r)
    for k, lst in grp.items():
        # 找同书其他 test 编号推断缺号
        nums = sorted({int(re.sub(r"\D", "", x["test"] or "0") or 0) for x in rows
                       if x.get("cam") == k[0] and x.get("paper_type") == k[1] and x.get("test", "").startswith("Test ") and x["test"] != "Test ?"})
        # 取该位置前后最近的数
        for r in lst:
            before = [x for x in rows if x["page"] < r["page"] and x.get("cam") == k[0] and x.get("paper_type") == k[1] and x.get("test", "").startswith("Test ") and x["test"] != "Test ?"]
            after = [x for x in rows if x["page"] > r["page"] and x.get("cam") == k[0] and x.get("paper_type") == k[1] and x.get("test", "").startswith("Test ") and x["test"] != "Test ?"]
            if before and after:
                b1 = before[-1]["test"]; a1 = after[0]["test"]
                try:
                    r["test"] = f"Test {int(re.sub(r'\D','',b1))+1}" if re.sub(r"\D","",b1) and re.sub(r"\D","",a1) else a1
                except Exception:
                    r["test"] = a1
    for i, r in enumerate(rows):
        r["id"] = f"p-{i+1:04d}"
        r.pop("_rep", None)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(events, open(os.path.join(ROOT, "data", "ch6_events.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print("rows:", len(rows))
    print("antonym rows:", sum(1 for r in rows if r["antonym"]))
    print("events:", Counter(e[2] for e in events))
    print("cam/type missing:", sum(1 for r in rows if not r["cam"]), " test missing:", sum(1 for r in rows if not r["test"]))
    print("qnum missing:", sum(1 for r in rows if r["qnum"] is None))
    print("problems:", len(problems))
    for p in problems[:25]:
        print("  ", p)
    # per page counts
    pc = Counter(r["page"] for r in rows)
    low = [(p, pc.get(p, 0)) for p in PAGES if pc.get(p, 0) < 15]
    print("pages with <15 rows:", low[:30], "count", len(low))


if __name__ == "__main__":
    main()
