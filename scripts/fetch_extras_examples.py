# -*- coding: utf-8 -*-
"""为同义词扩展库(syn_extras.json)中尚无例句的词抓取双语例句，合并进 data/examples.json
输出结构 {word_lower: [[en, zh], ...]}，每个扩展词最多 2 条。
用法: python scripts/fetch_extras_examples.py
"""
import os, json, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from fetch_examples import fetch_one, pick, OUT

ROOT = r"F:\gaoqian\ielts-synonym-app"
SX = os.path.join(ROOT, "data", "syn_extras.json")


def main():
    sx = json.load(open(SX, encoding="utf-8"))
    ex = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    todo = [k for k in sx if not ex.get(k)]
    print("extras:", len(sx), "missing ex:", len(todo), flush=True)
    # 多词短语/入声词没有词典例句接口结果，跳过重试（缓存 tries 已够）
    done = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(fetch_one, k, False) for k in todo]
        for f in futs:
            k, rec = f.result()
            done += 1
            cand = rec.get("ex") or []
            orig = (sx.get(k) or {}).get("w") or k
            got = pick(orig, cand, 1) if cand else []
            if got:
                ex[k] = got
            elif k not in ex:
                ex[k] = []
            if done % 50 == 0:
                print(" ", done, "/", len(todo), round(time.time() - t0, 1), "s", flush=True)
    json.dump(ex, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    ok = sum(1 for k in sx if ex.get(k))
    print("extras with examples:", ok, "/", len(sx), "time", round(time.time() - t0, 1), "s")
    miss = [k for k in sx if not ex.get(k)]
    print("still missing:", len(miss), miss[:40])


if __name__ == "__main__":
    main()
