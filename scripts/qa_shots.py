# -*- coding: utf-8 -*-
"""用本机 Chrome 做无头 QA：逐页截图 + 控制台报错收集 + 基本交互流程"""
import os, sys, time, json
from playwright.sync_api import sync_playwright

ROOT = r"F:\gaoqian\ielts-synonym-app"
SHOT = os.path.join(ROOT, "logs", "shots")
os.makedirs(SHOT, exist_ok=True)
URL = "http://127.0.0.1:8766/index.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

errs = []


def shot(page, name, full=False):
    p = os.path.join(SHOT, name + ".png")
    try:
        page.screenshot(path=p, full_page=full, animations="disabled", timeout=8000)
    except Exception as e:
        print("  [shot failed]", name, str(e)[:120])
    return p



def close_sheet(page):
    try:
        if page.is_visible("#sheetClose"):
            page.click("#sheetClose", timeout=4000)
    except Exception as e:
        print("  [close_sheet]", str(e)[:80])
    page.wait_for_timeout(350)


def close_modal(page):
    try:
        if page.is_visible("#mClose"):
            page.click("#mClose", timeout=4000)
    except Exception as e:
        print("  [close_modal]", str(e)[:80])
    page.wait_for_timeout(300)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, headless=True)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                             locale="zh-CN")
        page = ctx.new_page()
        page.on("console", lambda m: errs.append(("console", m.type, m.text)) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errs.append(("pageerror", str(e))))

        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(600)
        shot(page, "01_home")
        print("home title:", page.title())
        print("stats:", page.inner_text("#homeDate"), "|", page.inner_text("#stDueW"), page.inner_text("#stNewW"), page.inner_text("#stDueP"))

        # ---- 1. 单词闪卡
        page.click("#btnStartWord")
        page.wait_for_timeout(500)
        shot(page, "02_word_front")
        body = page.inner_text("#sheetBody")
        print("word front has:", body[:60].replace("\n", " / "))
        # 点显示答案
        card = page.query_selector(".fc")
        if card:
            card.click()
            page.wait_for_timeout(300)
            shot(page, "03_word_back")
            print("back text:", page.inner_text("#sheetBody")[:120].replace("\n", " / "))
            # 评分：认识
            btn = page.query_selector(".rate button:nth-child(2)") or page.query_selector(".rate button")
            if btn:
                btn.click()
                page.wait_for_timeout(350)
                shot(page, "04_word_next")
        # 关闭会话
        close_sheet(page)

        # ---- 2. 替换对闪卡
        page.click("#btnStartPair")
        page.wait_for_timeout(500)
        shot(page, "05_pair_front")
        card = page.query_selector(".fc")
        if card:
            card.click(); page.wait_for_timeout(300)
            shot(page, "06_pair_back")
            print("pair back:", page.inner_text("#sheetBody")[:120].replace("\n", " / "))
        page.click("#sheetClose"); page.wait_for_timeout(400)

        # ---- 3. 四种模式
        for mode, nm in [("choice", "07_quiz_choice"), ("match", "08_quiz_match"), ("spell", "09_quiz_spell"), ("pchoice", "10_quiz_pchoice")]:
            page.click(f".mode[data-mode='{mode}']")
            page.wait_for_timeout(600)
            shot(page, nm)
            t = page.inner_text("#sheetBody")[:100].replace("\n", " / ")
            print(f"mode {mode}:", t)
            # 若有选项，点第一个
            opt = page.query_selector(".opt")
            if opt:
                opt.click(); page.wait_for_timeout(400)
                shot(page, nm + "_ans")
            inp = page.query_selector(".spell-input")
            if inp:
                inp.fill("test"); page.wait_for_timeout(200)
                b = page.query_selector(".spell-go")
                if b:
                    b.click(); page.wait_for_timeout(300)
                shot(page, nm + "_ans")
            close_sheet(page)

        # ---- 4. 词库
        page.click("nav button[data-tab='words']")
        page.wait_for_timeout(500)
        shot(page, "11_words")
        print("word rows:", len(page.query_selector_all("#wordList .item")))
        page.fill("#wordSearch", "abandon")
        page.wait_for_timeout(400)
        shot(page, "12_words_search")
        print("search rows:", len(page.query_selector_all("#wordList .item")))
        # 打开词详情
        row = page.query_selector("#wordList .item")
        if row:
            row.click(); page.wait_for_timeout(400)
            shot(page, "13_word_modal")
            txt = page.inner_text("#modalBox")[:120].replace("\n", " / ")
            print("modal:", txt)
            close_modal(page)

        # ---- 5. 替换对
        page.click("nav button[data-tab='pairs']")
        page.wait_for_timeout(600)
        shot(page, "14_pairs")
        print("pair rows:", len(page.query_selector_all("#pairList .item")))
        pr = page.query_selector("#pairList .item")
        if pr:
            pr.click(); page.wait_for_timeout(400)
            shot(page, "15_pair_modal")
            print("pair modal:", page.inner_text("#modalBox")[:100].replace("\n", " / "))
            close_modal(page)

        # ---- 6. 练习页
        page.click("nav button[data-tab='quiz']")
        page.wait_for_timeout(500)
        shot(page, "16_quiz_page", full=True)

        # ---- 7. 我的
        page.click("nav button[data-tab='me']")
        page.wait_for_timeout(500)
        shot(page, "17_me", full=True)
        print("me stats:", page.inner_text("#meStats").replace("\n", " / ")[:120])

        # ---- 8. 刷新后持久化
        page.reload(wait_until="networkidle"); page.wait_for_timeout(500)
        ls = page.evaluate("localStorage.getItem('ielts_syn_v1')")
        print("ls len:", len(ls or ""))
        shot(page, "18_home_after_reload")

        br.close()

    print("\n=== console/page errors:", len(errs))
    for e in errs[:30]:
        print("  ", e)


if __name__ == "__main__":
    main()
