# -*- coding: utf-8 -*-
"""v2 前端回归：背词范围、章节进度、词库章节/分组、闪卡（第2-5章）、练习兼容"""
import os, sys, json
from playwright.sync_api import sync_playwright

ROOT = r"F:\gaoqian\ielts-synonym-app"
SHOT = os.path.join(ROOT, "logs", "shots_v2")
os.makedirs(SHOT, exist_ok=True)
URL = "http://127.0.0.1:8766/index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

errs = []
fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def shot(page, name, full=False):
    try:
        page.screenshot(path=os.path.join(SHOT, name + ".png"), full_page=full, animations="disabled", timeout=8000)
    except Exception as e:
        print("  [shot failed]", name, str(e)[:100])


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, headless=True)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="zh-CN")
        page = ctx.new_page()
        page.on("console", lambda m: errs.append(("console", m.type, m.text)) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errs.append(("pageerror", str(e))))

        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(700)
        shot(page, "01_home", full=True)

        # ---- 首页：范围 chips + 章节进度
        chips = page.locator("#scopeFilters .fchip")
        n = chips.count()
        txts = [chips.nth(i).inner_text() for i in range(n)]
        print("scope chips:", txts)
        ok(n == 6 and "全部 4351" in txts[0] and any("第2章 357" in t for t in txts), "首页背词范围 chips（全部+5章）")
        rows = page.locator("#tierProgress .tier-row")
        rtxt = [rows.nth(i).inner_text().replace("\n", " ") for i in range(rows.count())]
        print("tier rows:", rtxt)
        ok(rows.count() == 5 and "376" in rtxt[0] and "1393" in rtxt[4], "章节进度 5 行（含 376 / 1393）")
        ok("已学 0 / 4351" in page.inner_text("#overallTxt"), "overallTxt = 已学 0 / 4351")

        # ---- 切到第2章
        page.locator("#scopeFilters .fchip", has_text="第2章").click()
        page.wait_for_timeout(300)
        sc = page.evaluate("JSON.parse(localStorage.getItem('ielts_syn_v1')).set.scope")
        ok(sc == 2, "scope 持久化为 2（实际 %r）" % (sc,))
        btn = page.inner_text("#btnStartWord")
        print("btnStartWord:", btn)
        ok("背单词 (" in btn, "背单词按钮带数量")
        shot(page, "02_home_ch2", full=True)

        # ---- 背单词（第2章）
        page.click("#btnStartWord")
        page.wait_for_timeout(500)
        card_id = page.evaluate("(function(){var c=document.querySelector('#fc');return c?1:0})()")
        ok(card_id == 1, "闪卡已打开")
        tl = page.inner_text(".tierline") if page.locator(".tierline").count() else ""
        print("card tierline:", tl, "| word:", page.inner_text(".word"))
        ok("第2章" in tl, "闪卡徽标显示第2章")
        page.click("#fc")
        page.wait_for_timeout(400)
        back = page.inner_text(".back") if page.locator(".back").count() else ""
        print("back snippet:", back.replace("\n", " | ")[:220])
        ok("第2章 功能考点词" in back, "背面 subcap 含章节+分组")
        ns = page.locator(".back .synwrap .s").count()
        print("clickable syn chips:", ns)
        ok(ns > 0, "背面同近义词可点击 chip > 0")
        shot(page, "03_card_back_ch2", full=True)

        # 点第一个可点击同义词 → 跳转 → 返回
        first_syn = page.locator(".back .synwrap .s").first.inner_text()
        page.locator(".back .synwrap .s").first.click()
        page.wait_for_timeout(400)
        ok(page.locator("#jumpBack").count() == 1, "同义词跳转出现返回条")
        jb = page.inner_text("#jumpBack") if page.locator("#jumpBack").count() else ""
        print("jump back bar:", jb)
        shot(page, "04_jump_syn", full=True)
        if page.locator("#jumpBack").count():
            page.click("#jumpBack")
            page.wait_for_timeout(400)
        # 翻回原卡并评分
        page.click("#fc")
        page.wait_for_timeout(300)
        if page.locator(".rate button").count():
            page.locator(".rate button").nth(2).click()
            page.wait_for_timeout(400)
        ok(page.locator("#fc").count() == 1 or page.locator(".sum").count() == 1, "评分后进入下一张或总结")
        page.click("#sheetClose")
        page.wait_for_timeout(400)

        # ---- 切回全部
        page.locator("#scopeFilters .fchip", has_text="全部").click()
        page.wait_for_timeout(300)
        ok(page.evaluate("JSON.parse(localStorage.getItem('ielts_syn_v1')).set.scope") == "all", "scope 切回 all")

        # ---- 词库
        page.locator(".nav button[data-tab='words']").click()
        page.wait_for_timeout(500)
        wchips = page.locator("#wordFilters .fchip")
        wtxt = [wchips.nth(i).inner_text() for i in range(wchips.count())]
        print("word chips:", wtxt)
        ok(len(wtxt) == 7 and "全部 4351" in wtxt[0], "词库章节 chips 7 个")
        ok("共 4351 个词条" in page.inner_text("#wordCount"), "词库默认 4351 条")
        page.locator("#wordFilters .fchip", has_text="第4章").click()
        page.wait_for_timeout(400)
        ok("共 1401 个词条" in page.inner_text("#wordCount"), "第4章 1401 条")
        gchips = page.locator("#wordGroups .fchip")
        gt = [gchips.nth(i).inner_text() for i in range(gchips.count())]
        print("group chips:", gt[:4], "...", len(gt))
        ok(len(gt) == 31 and gt[1] == "Group 1", "第4章分组 chips 31 个")
        page.locator('#wordGroups .fchip[data-g="Group 1"]').click()
        page.wait_for_timeout(400)
        wc = page.inner_text("#wordCount")
        print("after group:", wc)
        ok("共 " in wc, "分组筛选后计数")
        shot(page, "05_words_ch4_group", full=True)
        # 搜索第2章词
        page.locator("#wordFilters .fchip", has_text="第2章").click()
        page.wait_for_timeout(300)
        ok("共 357 个词条" in page.inner_text("#wordCount"), "第2章 357 条")
        page.fill("#wordSearch", "purpose")
        page.wait_for_timeout(400)
        lst = page.inner_text("#wordList")[:160].replace("\n", " | ")
        print("search purpose:", lst)
        ok("purpose" in lst.lower() and "目的" in lst, "搜索 purpose 命中第2章词义")
        shot(page, "06_words_search", full=True)
        # 打开详情弹窗
        page.locator("#wordList .item").first.click()
        page.wait_for_timeout(400)
        m = page.inner_text("#modalBox").replace("\n", " | ")
        print("modal:", m[:220])
        ok("第2章" in m and "原书第" in m and "常用短语" in m, "详情弹窗含章节徽标/页码/短语")
        shot(page, "07_modal_ch2", full=True)
        page.click("#mClose")
        page.wait_for_timeout(250)
        page.fill("#wordSearch", "")

        # ---- 练习（第3章范围）
        page.locator(".nav button[data-tab='home']").click()
        page.wait_for_timeout(300)
        page.locator("#scopeFilters .fchip", has_text="第3章").click()
        page.wait_for_timeout(300)
        page.locator(".nav button[data-tab='quiz']").click()
        page.wait_for_timeout(400)
        # 四选一
        page.locator("#page-quiz .mode[data-mode='choice']").click()
        page.wait_for_timeout(500)
        qw = page.inner_text(".q-word") if page.locator(".q-word").count() else ""
        opts = page.locator("#opts .opt").count()
        print("choice q:", qw, "opts:", opts)
        ok(bool(qw) and opts >= 2, "同义四选一可用（第3章范围）")
        page.locator("#opts .opt").first.click()
        page.wait_for_timeout(300)
        ok(page.locator("#nextQ").count() == 1, "四选一作答后出现下一题")
        shot(page, "08_quiz_choice", full=True)
        page.click("#sheetClose")
        page.wait_for_timeout(300)
        # 拼写
        page.locator("#page-quiz .mode[data-mode='spell']").click()
        page.wait_for_timeout(500)
        ok(page.locator("#spellInput").count() == 1, "拼写挑战可用")
        page.click("#sheetClose")
        page.wait_for_timeout(300)
        # 配对
        page.locator("#page-quiz .mode[data-mode='match']").click()
        page.wait_for_timeout(500)
        ok(page.locator(".mitem").count() == 10, "同义配对 10 个格")
        page.click("#sheetClose")
        page.wait_for_timeout(300)
        # 替换对四选一
        page.locator("#page-quiz .mode[data-mode='pchoice']").click()
        page.wait_for_timeout(500)
        ok(page.locator("#opts .opt").count() >= 2, "替换对四选一可用")
        page.click("#sheetClose")
        page.wait_for_timeout(300)

        # ---- 我的
        page.locator(".nav button[data-tab='me']").click()
        page.wait_for_timeout(400)
        ms = page.inner_text("#meStats").replace("\n", " | ")
        print("meStats:", ms[:180])
        ok("/ 4351" in ms, "我的页总数 4351")
        ok("第3章" in page.inner_text("#setScope"), "设置显示当前背词范围")
        shot(page, "09_me", full=True)

        # ---- 重新加载后 scope 保持
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(600)
        on = page.locator("#scopeFilters .fchip.on").inner_text()
        print("after reload scope on:", on)
        ok("第3章" in on, "刷新后背词范围保持第3章")
        # 清回 all
        page.locator("#scopeFilters .fchip", has_text="全部").click()
        page.wait_for_timeout(300)

        br.close()

    print("\n=== console errors:", len(errs))
    for e in errs[:20]:
        print("  ", e)
    print("=== FAILS:", len(fails))
    for f in fails:
        print("  FAIL:", f)
    return 0 if (not fails and not errs) else 1


if __name__ == "__main__":
    sys.exit(main())
