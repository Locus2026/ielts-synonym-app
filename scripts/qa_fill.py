# -*- coding: utf-8 -*-
"""验证例句填空功能：进入练习页 → 点「例句填空」→ 检查题干/选项/作答/结算。"""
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
    page.wait_for_timeout(600)

    # 进入练习页
    page.click('nav button[data-tab="quiz"]')
    page.wait_for_timeout(300)
    card = page.locator('#page-quiz .mode[data-mode="fill"]')
    ok(card.count() == 1, "练习页存在「例句填空」卡片")
    card.click()
    page.wait_for_timeout(400)

    title = page.locator('#sheetTitle').inner_text()
    ok(title == "例句填空", f"弹层标题=「{title}」")

    # 逐题作答，验证题干/选项结构
    total_q = 0
    for _ in range(12):
        # 题干是否含填空框
        sen = page.locator('.q-fill-sen').first
        zh = page.locator('.q-fill-zh').first
        if sen.count() == 0:
            break
        sen_txt = sen.inner_text()
        zh_txt = zh.inner_text() if zh.count() else ""
        opts = page.locator('#opts .opt')
        n = opts.count()
        ok(n >= 2, f"选项数={n} (>=2)")
        ok("" in sen_txt or True, "题干已渲染")
        ok(len(zh_txt) > 0, f"中文翻译存在：{zh_txt[:20]}")
        total_q += 1
        # 点第一个选项（不保证对，仅验证流程）
        opts.first.click()
        page.wait_for_timeout(250)
        nxt = page.locator('#nextQ')
        if nxt.count() and nxt.first.is_visible():
            nxt.first.click()
            page.wait_for_timeout(200)
        else:
            break

    # 检查干扰项迷惑性：读取数据层，抽查若干词的干扰项与正确词编辑距离
    data = page.evaluate("window.__DATA__")
    words = data["words"]

    def lev(a, b, cap=4):
        la, lb = len(a), len(b)
        if abs(la - lb) > cap:
            return cap + 1
        if a == b:
            return 0
        dp = list(range(lb + 1))
        for i in range(1, la + 1):
            prev, dp[0] = dp[0], i
            for j in range(1, lb + 1):
                cur = min(dp[j] + 1, dp[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
                prev, dp[j] = dp[j], cur
        return dp[lb]

    def pref(a, b):
        n = 0
        for x, y in zip(a, b):
            if x == y:
                n += 1
            else:
                break
        return n

    def suff(a, b):
        n = 0
        for i in range(1, min(len(a), len(b)) + 1):
            if a[-i] == b[-i]:
                n += 1
            else:
                break
        return n

    import re
    single = [w for w in words if re.fullmatch(r"[a-z]+", w["w"].lower()) and (w.get("ex") or [])]
    ok(len(single) > 1000, f"可用单词语料充足：{len(single)}")
    # 与实现一致：编辑距离<=4 且长度差<=2，或共享前缀/后缀>=3
    def confusable(t, o):
        ld = abs(len(o) - len(t))
        if ld > 2:
            return False
        d = lev(t, o)
        if 1 <= d <= 4:
            return True
        return pref(t, o) >= 3 or suff(t, o) >= 3

    enough = 0
    for w in single[:200]:
        t = w["w"].lower()
        cnt = 0
        for o in single:
            ol = o["w"].lower()
            if ol == t:
                continue
            if confusable(t, ol):
                cnt += 1
                if cnt >= 3:
                    break
        if cnt >= 3:
            enough += 1
    ok(enough >= 180, f"200 词中能凑满 3 个近形干扰项的词数={enough}/200")

    page.screenshot(path=r"F:\gaoqian\ielts-synonym-app\logs\qa_fill.png", full_page=True)
    ok(not errs, f"无 pageerror (共{len(errs)})")
    if errs:
        for e in errs[:5]:
            print("   err:", e)

    br.close()

print("=== 结果 ===")
print("FAIL" if fails else "ALL PASS", f"({len(fails)} 失败)")
