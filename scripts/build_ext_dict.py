# -*- coding: utf-8 -*-
"""从 web/data.js 抽取精简词典，供 Chrome 扩展离线查词。
输出 ../ielts-reader-extension/dict.js
格式：window.__IETE_DICT__ = { w: {word: [ipa, meaning, "syn1|syn2"]}, p: {phrase: meaning} }
用法: python scripts/build_ext_dict.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "web", "data.js")
OUT = os.path.join(os.path.dirname(ROOT), "ielts-reader-extension", "dict.js")


def norm(s):
    s = (s or "").strip().lower()
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = re.sub(r"\s+", " ", s)
    return s


def main():
    raw = open(SRC, encoding="utf-8").read()
    start = raw.index("{")
    end = raw.rindex("}") + 1
    data = json.loads(raw[start:end])

    w = {}
    p = {}
    for it in data.get("words", []):
        word = norm(it.get("w"))
        if not word or word in w:
            continue
        ipa = (it.get("ipa") or "").strip()
        mean = (it.get("m") or "").strip()
        syn = "|".join(s.strip() for s in (it.get("s") or []) if s and s.strip())
        w[word] = [ipa, mean, syn]
        for ph in it.get("ph") or []:
            if not isinstance(ph, (list, tuple)) or len(ph) < 2:
                continue
            k = norm(ph[0])
            # 去掉 〔〕 标注的不定变体，避免误命中
            if not k or "〔" in k or "〕" in k:
                continue
            if k not in p:
                p[k] = (ph[1] or "").strip()
    out = {"w": w, "p": p}
    js = "window.__IETE_DICT__=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(js)
    print("words:", len(w), "phrases:", len(p), "bytes:", len(js))


if __name__ == "__main__":
    main()
