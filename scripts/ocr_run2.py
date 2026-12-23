# -*- coding: utf-8 -*-
"""并行 OCR（第2-5章：PDF 31-184 页）。每页输出 data/ocr/page_XXX.json（与第1/6章同格式）"""
import os, json, time
from multiprocessing import Pool

PDF = r"C:\Users\叶\Downloads\考点词真经 剑19版（最终版）.pdf"
OUT = r"F:\gaoqian\ielts-synonym-app\data\ocr"
DPI = 200
PAGES = list(range(31, 185))  # 1-based PDF 页码

_g = {}


def init():
    import pymupdf
    from rapidocr_onnxruntime import RapidOCR
    _g["doc"] = pymupdf.open(PDF)
    _g["eng"] = RapidOCR()


def work(pg):
    outp = os.path.join(OUT, f"page_{pg:03d}.json")
    if os.path.exists(outp):
        return (pg, "skip")
    try:
        import numpy as np
        doc, eng = _g["doc"], _g["eng"]
        pix = doc[pg - 1].get_pixmap(dpi=DPI, alpha=False)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        res, _ = eng(img)
        items = []
        if res:
            for box, txt, score in res:
                items.append({
                    "box": [[round(float(p[0]), 1), round(float(p[1]), 1)] for p in box],
                    "text": txt,
                    "score": round(float(score), 3),
                })
        rec = {"pdf_page": pg, "w": pix.width, "h": pix.height, "dpi": DPI, "items": items}
        tmp = outp + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False)
        os.replace(tmp, outp)
        return (pg, len(items))
    except Exception as e:
        return (pg, "ERR " + repr(e)[:120])


if __name__ == "__main__":
    t0 = time.time()
    todo = [p for p in PAGES if not os.path.exists(os.path.join(OUT, f"page_{p:03d}.json"))]
    print(f"total {len(PAGES)}, todo {len(todo)}", flush=True)
    done = 0
    with Pool(4, initializer=init) as pool:
        for pg, r in pool.imap_unordered(work, todo):
            done += 1
            if done % 10 == 0 or (isinstance(r, str) and r.startswith("ERR")):
                print(f"[{done}/{len(todo)}] p{pg} {r} elapsed={time.time()-t0:.0f}s", flush=True)
    print(f"ALL DONE {done} pages in {time.time()-t0:.0f}s", flush=True)
