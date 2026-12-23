# -*- coding: utf-8 -*-
"""第2–5章词条终检修订：
1) 7 个 OCR 无法辨认的彩色词头（对照原书页面图人工核对）+ 3 处拼写粘连
2) 单个单词缺词性前缀的：只在有把握时补（词典仅一个词性 / 词尾与词典词性一致 / 释义内已有第二个词性标记）
3) 修正 'ly' 副词被误标成 adj.、OCR 噪声（n。 / 词性后句号 / 省略号残留 '·' / 'ad v.'）
用法: python scripts/fix_ch25_polish.py   （clean_ch25_v2.py → 本脚本 → fetch_ch25_dict.py → 本脚本(补新词) → build_web_data_v2.py）
"""
import os, json, re

ROOT = r"F:\gaoqian\ielts-synonym-app"
WP = os.path.join(ROOT, "data", "words_ch25.json")
DP = os.path.join(ROOT, "data", "ch25_dict.json")

HEAD_FIX = {
    "isnpe": "adjust", "euney": "fauna", "snuoq": "bonus", "snowouogne": "autonomous",
    "uoidope": "adoption", "uodde": "appoint", "ueq": "ban",
    "Revenueand Customs": "Revenue and Customs",
    "adapted ness": "adaptedness",
    "NewZealander": "New Zealander",
    "concent rat eon": "concentration",
}
EXACT = {
    ("c2-015", "originate"): "引起，起源（original adj. 最初的；origin n. 起源）",
    ("c2-037", "thus"): "adv. 因此",
    ("c2-076", "conversely"): "adv. 相反地",
    ("c4-1223", "trigger"): "v. 触发；引起 n. 扳机",
    ("c4-1306", "ban"): "v. 禁止",
    ("c5-772", "New Zealander"): "n. 新西兰人",
    ("c5-1047", "Revenue and Customs"): "n. 税务及海关总署",
    ("c5-1216", "supply"): "n. 供给 v. 提供",
    ("c4-694", "leisurely"): "adj. 悠闲的 adv. 悠闲地",
    ("c4-803", "normally"): "adv. 通常地",
    ("c4-414", "consciously"): "adv. 自觉地，有意识地",
}
POS_RE = re.compile(r"^([a-z]{1,4})\.\s*")
INNER_RE = re.compile(r"[\u4e00-\u9fff]\s*([a-z]{1,4})\.")
SINGLE_RE = re.compile(r"^[A-Za-z][A-Za-z\-]*$")
NOM = ("tion", "sion", "ment", "ness", "ity", "ism", "ist", "ure", "age", "ship", "hood", "ance", "ence")
ADJ = ("ous", "ful", "able", "ible", "ive", "al", "ic", "ary", "less", "ant", "ent")
VERB = ("ize", "ise", "ify")


def norm(s):
    s = (s or "").strip()
    s = re.sub(r"ad\s+v\.\s*", "adv. ", s)
    s = re.sub(r"([a-z]{1,4})。\s*", r"\1. ", s)          # n。 → n.
    s = re.sub(r"([a-z]{1,4}\.)\s*。\s*", r"\1 ", s)        # n.。 → n.
    s = s.replace("……·", "……").replace("…·", "…")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^([a-z]{1,4}\.)\s*(?=[\u4e00-\u9fff])", r"\1 ", s)
    s = re.sub(r"([\u4e00-\u9fff])([a-z]{1,4}\.)", r"\1 \2", s)
    s = re.sub(r"([a-z]{1,4}\.)(?=[\u4e00-\u9fff])", r"\1 ", s)
    return s


def suffix_pos(w):
    w = w.lower()
    if w.endswith("ly"):
        return "adv."
    if w.endswith(NOM):
        return "n."
    if w.endswith(VERB):
        return "v."
    if w.endswith(ADJ):
        return "adj."
    return None


def main():
    ws = json.load(open(WP, encoding="utf-8"))
    dt = json.load(open(DP, encoding="utf-8"))
    stats = {"head": 0, "pos_single": 0, "pos_suffix": 0, "pos_alt": 0, "pos_none": 0, "ly_fix": 0}
    for w in ws:
        old = w["word"]
        if old in HEAD_FIX:
            w["word"] = HEAD_FIX[old]
            stats["head"] += 1
        word = w["word"]
        m = w["meaning"]
        if (w["id"], word) in EXACT:
            m = EXACT[(w["id"], word)]
        m = norm(m)
        if SINGLE_RE.match(word):
            mm = POS_RE.match(m)
            if mm and mm.group(1) == "adj" and word.lower().endswith("ly"):
                rest = m[mm.end():].strip()
                if re.search(r"地[。；，]?$", rest) and not INNER_RE.search(rest) and word.lower() not in ("likely", "costly"):
                    m = "adv. " + rest
                    stats["ly_fix"] += 1
                    mm = POS_RE.match(m)
            if not mm:
                e = dt.get(word.lower(), {}) or {}
                dpos = [p for p in (e.get("pos") or []) if p]
                inner = INNER_RE.search(m)
                pref = None
                if inner:
                    ip = inner.group(1) + "."
                    cand = [p for p in dpos if p != ip]
                    if cand:
                        pref = cand[0]
                    elif ip == "n.":
                        pref = "v."
                    elif ip == "v.":
                        pref = "n."
                    elif ip == "adj.":
                        pref = "adv."
                    if pref:
                        stats["pos_alt"] += 1
                else:
                    sp = suffix_pos(word)
                    if len(dpos) == 1:
                        pref = dpos[0]
                        stats["pos_single"] += 1
                    elif sp and sp in dpos:
                        pref = sp
                        stats["pos_suffix"] += 1
                if pref:
                    m = pref + " " + m
                else:
                    stats["pos_none"] += 1
        w["meaning"] = m
    json.dump(ws, open(WP, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("fixed:", stats)


if __name__ == "__main__":
    main()
