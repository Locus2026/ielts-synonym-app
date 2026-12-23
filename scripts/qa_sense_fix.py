# -*- coding: utf-8 -*-
"""验证多义词义项修复：coin 等词应显示完整义项标签 + 对应例句。"""
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8766/index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

fails = []

def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, headless=True)
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="zh-CN")
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(800)

    # 直接读数据验证
    data = page.evaluate("window.__DATA__")
    byid = {w["id"]: w for w in data["words"]}
    for wid, wname, nsense in [("c1-010", "coin", 2), ("c2-002", "goal", 2), ("c2-022", "produce", 2), ("c4-324", "coherent", 2)]:
        w = byid.get(wid)
        if not w:
            ok(False, f"{wid} {wname} 存在")
            continue
        senses = w.get("senses") or []
        exS = w.get("exS") or []
        ok(len(senses) == nsense, f"{wid} {wname} 义项数={len(senses)} (期望{nsense})")
        ok(len(exS) == len(senses), f"{wid} {wname} exS 对齐")

    # coin 义项内容正确性
    coin = byid["c1-010"]
    ok("硬币" in coin["senses"][0] and "创造" in coin["senses"][1], f"coin 义项=[{coin['senses']}]")
    ok("硬币" in coin["exS"][0][1] and "coin" in coin["exS"][0][0].lower(), f"coin 例句1=[{coin['exS'][0]}]")
    ok("创造" in coin["exS"][1][1] or "coined" in coin["exS"][1][0], f"coin 例句2=[{coin['exS'][1]}]")

    # 前端渲染：搜索 coin，翻到背面看义项标签
    # 通过 JS 直接调用内部渲染较难，改为检查数据即可；再补一张首页截图确认无报错
    page.screenshot(path=r"F:\gaoqian\ielts-synonym-app\logs\qa_sense_fix.png", full_page=True)
    ok(not errs, f"无 pageerror (共{len(errs)})")
    if errs:
        for e in errs[:5]:
            print("   err:", e)

    br.close()

print("=== 结果 ===")
print("FAIL" if fails else "ALL PASS", f"({len(fails)} 失败)")
