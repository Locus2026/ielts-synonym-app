# -*- coding: utf-8 -*-
"""从第6章每页的题号列提取 题号锚点：颜色阈值分割 + 连通域 + recognition-only"""
import json, re, os
import numpy as np
import pymupdf, cv2
from rapidocr_onnxruntime import RapidOCR

ROOT = r"F:/gaoqian/ielts-synonym-app"
PDF = r"C:/Users/叶/Downloads/考点词真经 剑19版（最终版）.pdf"
OUT = os.path.join(ROOT, "data", "ch6_anchors.json")
PAGES = range(186, 365)
DPI = 300
SC = DPI / 200.0  # 与 OCR 坐标(200dpi)换算


def tokens_of_page(eng, doc, pg):
    page = doc[pg - 1]
    x0, x1 = 120 * SC, 245 * SC
    y0, y1 = 170 * SC, 1610 * SC
    pix = page.get_pixmap(dpi=DPI, clip=pymupdf.Rect(x0 * 72 / DPI, y0 * 72 / DPI, x1 * 72 / DPI, y1 * 72 / DPI))
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).astype(np.int16)
    R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = (R + G + B) / 3
    mask = (((R - G) > 22) & (lum < 210)).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
    comps = []
    for i in range(1, n):
        x, y, w, h, area = [int(v) for v in stats[i]]
        if 6 <= w <= 46 and 16 <= h <= 60 and area >= 22 and area <= 900:
            comps.append([x, y, w, h])
    # 水平合并同一数字的多位（如 38）
    comps.sort(key=lambda c: (c[1], c[0]))
    merged = []
    used = [False] * len(comps)
    for i, c in enumerate(comps):
        if used[i]:
            continue
        gx0, gy0, gx1, gy1 = c[0], c[1], c[0] + c[2], c[1] + c[3]
        used[i] = True
        changed = True
        while changed:
            changed = False
            for j, d in enumerate(comps):
                if used[j]:
                    continue
                # y 重叠且水平靠近
                oy = min(gy1, d[1] + d[3]) - max(gy0, d[1])
                gapx = max(d[0] - gx1, gx0 - (d[0] + d[2]))
                if oy >= 0.6 * min(gy1 - gy0, d[3]) and gapx <= 14:
                    gx0 = min(gx0, d[0]); gx1 = max(gx1, d[0] + d[2])
                    gy0 = min(gy0, d[1]); gy1 = max(gy1, d[1] + d[3])
                    used[j] = True
                    changed = True
        merged.append((gx0, gy0, gx1, gy1))
    out = []
    for gx0, gy0, gx1, gy1 in merged:
        w, h = gx1 - gx0, gy1 - gy0
        if w > 115 or h > 60:
            continue  # 排除表头等杂块
        sub = mask[max(0, gy0 - 6):gy1 + 6, max(0, gx0 - 6):gx1 + 6]
        img = ((1 - sub) * 255).astype(np.uint8)
        pad = np.full((img.shape[0] + 20, img.shape[1] + 28), 255, dtype=np.uint8)
        pad[10:10 + img.shape[0], 14:14 + img.shape[1]] = img
        res = eng(np.stack([pad] * 3, -1), use_det=False, use_cls=False, use_rec=True)
        try:
            txt = res[0][0][1]
            score = float(res[0][0][2]) if len(res[0][0]) > 2 else 0
        except Exception:
            continue
        txt = re.sub(r"\s+", "", str(txt))
        if re.fullmatch(r"\d{1,2}", txt):
            yc200 = (y0 + (gy0 + gy1) / 2.0) / SC
            xc200 = (x0 + (gx0 + gx1) / 2.0) / SC
            out.append({"page": pg, "y": round(yc200, 1), "x": round(xc200, 1), "num": int(txt), "score": round(score, 3)})
    out.sort(key=lambda a: a["y"])
    return out


def main():
    doc = pymupdf.open(PDF)
    eng = RapidOCR()
    all_a = []
    for pg in PAGES:
        toks = tokens_of_page(eng, doc, pg)
        all_a.extend(toks)
    json.dump(all_a, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    pc = Counter(a["page"] for a in all_a)
    print("anchors:", len(all_a), " pages with 0:", [p for p in PAGES if pc.get(p, 0) == 0][:20])
    print("sample p286:", [(a["y"], a["num"]) for a in all_a if a["page"] == 286])
    print("sample p287:", [(a["y"], a["num"]) for a in all_a if a["page"] == 287])
    print("low score:", [(a["page"], a["y"], a["num"], a["score"]) for a in all_a if a["score"] < 0.75][:25])


if __name__ == "__main__":
    main()
