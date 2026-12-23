# -*- coding: utf-8 -*-
"""解析第6章 同义替换清单 v3：
底纹带分行 → 题目/原文配对 → 跨列合并/原文缺失的行做列裁剪重OCR修复
→ 题号按锚点中点归属 → 记录 真题/Test/A类G类。
"""
import os, re, json, bisect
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


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*([,;:，；])\s*", r"\1", s)
    return s


def ocr_region(eng, doc, pg, a, b, x0_, x1_):
    page = doc[pg - 1]
    rect = pymupdf.Rect(x0_ * 72 / 200, (a - 6) * 72 / 200, x1_ * 72 / 200, (b + 6) * 72 / 200)
    pix = page.get_pixmap(dpi=300, clip=rect)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    res, _ = eng(img)
    if not res:
        return ""
    arr = []
    for box, txt, sc in res:
        yy = float(np.mean([p[1] for p in box]))
        xx = float(np.min([p[0] for p in box]))
        arr.append((yy, xx, str(txt).strip()))
    arr.sort()
    return tidy(" ".join(t for _, _, t in arr))


def main():
    doc = pymupdf.open(PDF)
    rows, anchors, events, problems, repairs = [], [], [], [], []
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
        hdr_ys = [yc(it) for it in data["items"] if it["text"].strip() in ("题号", "题目", "原文")]
        if hdr_ys:
            first_hdr = min(hdr_ys)
            body = [it for it in body if yc(it) >= first_hdr + 18]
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
        runs = tint_runs(doc, pg)
        bands = [(a, b) for a, b in runs]
        for k in range(len(runs) - 1):
            g0, g1 = runs[k][1] + 1, runs[k + 1][0] - 1
            if 12 <= g1 - g0 <= 520:
                bands.append((g0, g1))
        first_y = min([yc(it) for it in body], default=None)
        last_y = max([yc(it) for it in body], default=None)
        if runs and first_y is not None and first_y < runs[0][0] - 8:
            bands.append((max(180, first_y - 25), runs[0][0] - 1))
        if runs and last_y is not None and last_y > runs[-1][1] + 8:
            bands.append((runs[-1][1] + 1, min(h - 40, last_y + 25)))
        bands.sort()
        mb = []
        for a, b in bands:
            if mb and a <= mb[-1][1]:
                continue
            mb.append((a, b))
        bands = mb
        for it in nums:
            anchors.append({"page": pg, "y": yc(it), "num": int(it["text"].strip())})
        for a, b in bands:
            mm = sorted([it for it in mids if a - 4 <= yc(it) <= b + 4], key=yc)
            rr = sorted([it for it in rights if a - 4 <= yc(it) <= b + 4], key=yc)
            if not mm and not rr:
                continue
            mid_txt = tidy(" ".join(it["text"] for it in mm))
            anti = False
            rt = []
            for it in rr:
                t = it["text"].strip()
                if t == "反":
                    anti = True
                    continue
                if t.endswith("反") and len(t) > 1:
                    anti = True
                    t = t[:-1].strip()
                rt.append(t)
            right_txt = tidy(" ".join(rt))
            row = {"page": pg, "y": (a + b) / 2, "question": mid_txt, "passage": right_txt,
                   "antonym": anti, "band": [a, b], "_rep": False}
            if not mm or not rr:
                row["_rep"] = True
                repairs.append(row)
            rows.append(row)
    # ---------- 修复：列裁剪重 OCR ----------
    if repairs:
        from rapidocr_onnxruntime import RapidOCR
        eng = RapidOCR()
        for row in repairs:
            a, b = row["band"]
            pg = row["page"]
            m = ocr_region(eng, doc, pg, a, b, 196, 505)
            r = ocr_region(eng, doc, pg, a, b, 505, 1060)
            if m:
                row["question"] = m
            if r:
                if r.endswith("反"):
                    row["antonym"] = True
                    r = r[:-1].strip()
                row["passage"] = r
            if not row["question"] or not row["passage"]:
                problems.append((pg, f"repair_failed band={a}-{b} q={row['question'][:30]} p={row['passage'][:30]}"))
    # ---------- 事件归属（rows 与 anchors 共用） ----------
    rows.sort(key=lambda r: (r["page"], r["y"]))
    anchors.sort(key=lambda x: (x["page"], x["y"]))
    MANUAL = {
        (199, 653): ("proportion", "%"),
        (228, 1042): ("used", "on"),
        (278, 1155): ("prevent any possible danger", "never have a problem"),
        (331, 498): ("not be affected if it gets wet", "water...resistant"),
        (331, 1260): ("Oymyakon past and present", "Oymyakon is...It probably originated..."),
        (334, 1313): ("cheaper...sounds quite good", "a tight budget,...fair sound quality"),
        (340, 669): ("offers good value for money", "For the price, it's a tempting choice"),
    }
    for r in rows:
        key = (r["page"], r["band"][0])
        if key in MANUAL:
            r["question"], r["passage"] = MANUAL[key]
    # ---------- 题号归属（限定同一 Test 内） ----------
    # 人工校对：p284 的占位 "test" 实为 Test 3 的续表（真正的 Test 4 自 p286 中段开始）
    for k, e in enumerate(events):
        if e[2] == "test" and e[0] == 284 and e[3].strip().lower() == "test":
            events[k] = (e[0], e[1], e[2], "Test 3")
    events.sort(key=lambda e: (e[0], e[1]))
    evkey = [(e[0], e[1]) for e in events]

    def ctx_of(page, y):
        i = bisect.bisect_right(evkey, (page, y)) - 1
        cam = ptype = test = None
        for j in range(i, -1, -1):
            if events[j][2] == "book" and cam is None:
                m = re.search(r"真题\s*(\d+).*?([AG])类", events[j][3])
                if m:
                    cam, ptype = int(m.group(1)), m.group(2)
            if events[j][2] == "test" and test is None:
                test = events[j][3]
            if cam is not None and test is not None:
                break
        return cam, ptype, test

    for r in rows:
        r["cam"], r["paper_type"], r["test_raw"] = ctx_of(r["page"], r["y"])
    for a in anchors:
        a["cam"], a["paper_type"], a["test_raw"] = ctx_of(a["page"], a["y"])

    def norm(t):
        m = re.match(r"^[Tt]est\s*([0-9A-Da-d])?\s*$", (t or "").strip())
        if m and m.group(1):
            return "Test " + m.group(1).upper()
        return "Test ?"

    for r in rows:
        r["test"] = norm(r.get("test_raw"))
    for a in anchors:
        a["test"] = norm(a.get("test_raw"))

    def next_label(t):
        d = re.sub(r"\D", "", t)
        if d:
            return "Test " + str(int(d) + 1)
        return "Test " + chr(ord(t.split()[-1]) + 1)

    def fill_unknown(seq):
        known = [x["test"] != "Test ?" for x in seq]
        k = 0
        while k < len(seq):
            if known[k]:
                k += 1
                continue
            j = k
            while j < len(seq) and not known[j]:
                j += 1
            it = seq[k]
            prev_t = None
            for h in range(k - 1, -1, -1):
                if known[h] and seq[h]["cam"] == it["cam"] and seq[h]["paper_type"] == it["paper_type"]:
                    prev_t = seq[h]["test"]; break
            patch = None
            if prev_t:
                patch = next_label(prev_t)
                # 下一个已知若是 prev+1（而非 prev+2），说明未知段仍属 prev 之后的同一 Test
                for h in range(j, len(seq)):
                    if known[h] and seq[h]["cam"] == it["cam"] and seq[h]["paper_type"] == it["paper_type"]:
                        nxt = seq[h]["test"]
                        if nxt == patch:
                            pass
                        elif nxt == prev_t:
                            patch = prev_t
                        break
            for h in range(k, j):
                seq[h]["test"] = patch or "Test ?"
            k = j
    fill_unknown(rows)
    fill_unknown(anchors)

    # 同 Test 过滤后的题号归属
    for r in rows:
        rk = (r["cam"], r["paper_type"], r["test"])
        same = [a for a in anchors if (a["cam"], a["paper_type"], a["test"]) == rk]
        akey = [(a["page"], a["y"]) for a in same]
        idx = bisect.bisect_left(akey, (r["page"], r["y"]))
        prev = same[idx - 1] if idx - 1 >= 0 else None
        nxt = same[idx] if idx < len(same) else None
        if nxt is not None and prev is not None and nxt["page"] == prev["page"] == r["page"]:
            midy = (prev["y"] + nxt["y"]) / 2
            r["qnum"] = nxt["num"] if r["y"] > midy else prev["num"]
        elif nxt is not None and (prev is None or nxt["page"] == r["page"]):
            r["qnum"] = nxt["num"]
        elif prev is not None:
            r["qnum"] = prev["num"]
        else:
            r["qnum"] = None
    # ---------- 人工校对（逐页核对原书页面后确认） ----------
    # p226 y=792.5 的 pay|compensation 是剑12 Test 8 第40题（表头跨到新书标题下方，被误归入剑13）
    for r in rows:
        if r["page"] == 226 and abs(r["y"] - 792.5) <= 3:
            r["cam"], r["paper_type"], r["test"], r["qnum"] = 12, "A", "Test 8", 40
    # 剑18 Test 4（p286 中段起）与续表 p287：OCR 对题号列合并单元格识别错位，按原书页面人工校对
    QFIX = [
        (286, 754.5, 1), (286, 801.0, 1), (286, 846.5, 2), (286, 892.5, 2), (286, 938.0, 2),
        (286, 983.5, 3), (286, 1028.5, 4), (286, 1074.0, 4), (286, 1120.5, 5), (286, 1187.5, 5),
        (286, 1253.5, 6), (286, 1299.5, 6), (286, 1346.0, 6), (286, 1391.0, 6), (286, 1436.5, 6),
        (286, 1484.875, 7),
        (287, 243.5, 8), (287, 291.0, 8), (287, 336.0, 8), (287, 382.0, 8), (287, 428.5, 9),
        (287, 474.5, 9), (287, 542.0, 10), (287, 609.5, 10), (287, 654.5, 11), (287, 700.5, 12),
        (287, 747.5, 14), (287, 793.0, 14), (287, 838.5, 14), (287, 885.0, 15), (287, 931.0, 15),
        (287, 976.5, 16), (287, 1022.5, 16), (287, 1068.5, 17), (287, 1113.5, 18), (287, 1159.5, 19),
        (287, 1206.5, 20), (287, 1252.0, 20), (287, 1298.0, 20), (287, 1344.0, 21), (287, 1389.5, 21),
        (287, 1436.5, 22), (287, 1482.5, 22),
    ]
    for r in rows:
        for pg_, y_, q_ in QFIX:
            if r["page"] == pg_ and abs(r["y"] - y_) <= 3:
                r["qnum"] = q_
                break

    for i, r in enumerate(rows):
        r["id"] = f"p-{i+1:04d}"
        r.pop("_rep", None)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(events, open(os.path.join(ROOT, "data", "ch6_events.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print("rows:", len(rows), " repaired:", len(repairs))
    print("antonym:", sum(1 for r in rows if r["antonym"]))
    print("qnum missing:", sum(1 for r in rows if r["qnum"] is None))
    print("cam missing:", sum(1 for r in rows if r["cam"] is None), "test?:", sum(1 for r in rows if r["test"] == "Test ?"))
    print("problems:", len(problems))
    for p in problems[:20]:
        print("  ", p)
    bad_seq = []
    prev = None
    for r in rows:
        key = (r["cam"], r["paper_type"], r["test"])
        if prev is None or prev[0] != key:
            prev = (key, r["qnum"])
            continue
        if r["qnum"] is not None and prev[1] is not None and r["qnum"] < prev[1]:
            bad_seq.append((r["page"], key, prev[1], r["qnum"], r["question"][:24]))
        prev = (key, r["qnum"])
    print("qnum decrease events:", len(bad_seq))
    for b in bad_seq[:20]:
        print("  ", b)


if __name__ == "__main__":
    main()
