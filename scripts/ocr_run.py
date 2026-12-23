# -*- coding: utf-8 -*-
"""并行 OCR：第1章 (PDF 15-30) 与 第6章 (PDF 187-364)。每页输出 JSON。"""
import os, sys, json, time, traceback
from multiprocessing import Pool

PDF = r"C:\Users\叶\Downloads\考点词真经 剑19版（最终版）.pdf"
OUT = r"F:\gaoqian\ielts-synonym-app\data\ocr"
DPI = 200

PAGES = list(range(14, 30)) + list(range(186, 364))  # 0-based


def work(pno):
    outp = os.path.join(OUT, f"page_{pno+1:03d}.json")
    if os.path.exists(outp):
        return (pno, "skip")
    try:
        import numpy as np
        import pymupdf
        from rapidocr_onnxruntime import RapidOCR

        doc = pymupdf.open(PDF)
        page = doc[pno]
        pix = page.get_pixmap(dpi=DPI, alpha=False)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        eng = RapidOCR()
        res, _ = eng(img)
        items = []
        if res:
            for box, txt, score in res:
                items.append({
                    "box": [[round(float(p[0]), 1), round(float(p[1]), 1)] for p in box],
                    "text": txt,
                    "score": round(float(score), 3),
                })
        rec = {"pdf_page": pno + 1, "w": pix.width, "h": pix.height, "dpi": DPI, "items": items}
        tmp = outp + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False)
        os.replace(tmp, outp)
        doc.close()
        return (pno, len(items))
    except Exception as e:
        return (pno, "ERR " + repr(e)[:120])


if __name__ == "__main__":
    t0 = time.time()
    todo = [p for p in PAGES if not os.path.exists(os.path.join(OUT, f"page_{p+1:03d}.json"))]
    print(f"total pages {len(PAGES)}, todo {len(todo)}", flush=True)
    done = 0
    with Pool(8) as pool:
        for pno, r in pool.imap_unordered(work, todo):
            done += 1
            if done % 10 == 0 or isinstance(r, str) and r.startswith("ERR"):
                print(f"[{done}/{len(todo)}] p{pno+1} {r} elapsed={time.time()-t0:.0f}s", flush=True)
    print(f"ALL DONE {done} pages in {time.time()-t0:.0f}s", flush=True)
