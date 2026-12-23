# -*- coding: utf-8 -*-
"""验证艾宾浩斯错词复习：错词入队 → 首页显示 → 复习卡片 → 答对推进间隔 / 答错重置。"""
import json
from datetime import date
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8766/index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TODAY = date.today().isoformat()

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
    page.goto(URL, wait_until="domcontentloaded")
    page.wait_for_timeout(400)

    # 预置：一个词 c1-001 已答错，进入复习队列（due=今天）
    db = {"v": 1, "set": {"nw": 15, "np": 25, "scope": "all"},
          "items": {}, "hist": {}, "wrong": {"c1-001": 1},
          "review": {"c1-001": {"s": 0, "due": TODAY, "n": 1}}}
    page.evaluate("(db) => localStorage.setItem('ielts_syn_v1', JSON.stringify(db))", db)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_timeout(400)

    # 首页错词统计
    dwr = page.locator('#stDueWrong').inner_text()
    ok(dwr == "1", f"首页错词待复习={dwr}（期望1）")
    btn = page.locator('#btnStartWrong').inner_text()
    ok("错词复习" in btn and "1" in btn, f"错词复习按钮文字=「{btn}」")

    # 进入错词复习
    page.click('#btnStartWrong')
    page.wait_for_timeout(300)
    ok(page.locator('#sheetTitle').inner_text() == "错词复习", "弹层标题=错词复习")
    word = page.locator('.fc .word').inner_text().strip()
    ok(word == "resemble", f"第一张卡是 resemble（实际={word}）")

    # 翻面 → 出现评分按钮
    page.click('#fc')
    page.wait_for_timeout(200)
    ok(page.locator('.rate button.r2').count() == 1, "翻面后出现「认识」按钮")

    # 点「认识」→ stage 应推进到 1，due 延后 1 天，错题本删除该词
    page.click('.rate button.r2')
    page.wait_for_timeout(300)
    after = page.evaluate("JSON.parse(localStorage.getItem('ielts_syn_v1'))")
    r = after["review"]["c1-001"]
    ok(r["s"] == 1, f"答对后 stage={r['s']}（期望1）")
    ok(r["due"] > TODAY, f"答对后 due={r['due']} 已延后")
    ok("c1-001" not in after["wrong"], "答对后错题本已移除该词")

    # 关闭弹层
    page.click('#sheetClose')
    page.wait_for_timeout(200)

    # 再预置一个 stage=0 due=今天 的错词，测试「不认识」重置
    db2 = {"v": 1, "set": {"nw": 15, "np": 25, "scope": "all"},
           "items": {}, "hist": {}, "wrong": {"c1-002": 2},
           "review": {"c1-002": {"s": 3, "due": TODAY, "n": 2}}}
    page.evaluate("(db) => localStorage.setItem('ielts_syn_v1', JSON.stringify(db))", db2)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_timeout(300)
    page.click('#btnStartWrong')
    page.wait_for_timeout(200)
    page.click('#fc')
    page.wait_for_timeout(150)
    page.click('.rate button.r0')  # 不认识
    page.wait_for_timeout(300)
    after2 = page.evaluate("JSON.parse(localStorage.getItem('ielts_syn_v1'))")
    r2 = after2["review"]["c1-002"]
    ok(r2["s"] == 0, f"答错后 stage 重置为 0（实际={r2['s']}）")
    ok(r2["n"] >= 3, f"答错后累计错次 n={r2['n']}（期望>=3）")

    page.screenshot(path=r"F:\gaoqian\ielts-synonym-app\logs\qa_wrong.png", full_page=True)
    ok(not errs, f"无 pageerror (共{len(errs)})")
    if errs:
        for e in errs[:5]:
            print("   err:", e)

    br.close()

print("=== 结果 ===")
print("FAIL" if fails else "ALL PASS", f"({len(fails)} 失败)")
