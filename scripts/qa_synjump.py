# -*- coding: utf-8 -*-
"""验证：单词闪卡里点同义词 → 切到该词卡片 → 返回 / 继续背"""
import json
from playwright.sync_api import sync_playwright

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
URL = "http://127.0.0.1:8766/index.html"
SHOT = r"F:/gaoqian/ielts-synonym-app/logs/shots"


def card_word(page):
    return page.inner_text(".fc .word").strip()


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, headless=True, args=["--autoplay-policy=no-user-gesture-required"])
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="zh-CN")
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e) + " || " + (getattr(e, "stack", "") or "")))
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" and "jsdelivr" not in m.text and "ERR_CONNECTION" not in m.text else None)
        page.goto(URL, wait_until="load"); page.wait_for_timeout(500)

        # 1) 开始背单词
        page.click("#btnStartWord"); page.wait_for_timeout(500)
        w0 = card_word(page)
        page.click("#fc"); page.wait_for_timeout(300)
        chips = page.eval_on_selector_all(".fc .synwrap .s", "els => els.map(e => e.getAttribute('data-syn'))")
        allchip = page.eval_on_selector_all(".fc .synwrap span", "els => els.map(e => e.tagName + ':' + e.textContent + ':' + !!e.getAttribute('data-syn'))")
        print("原词:", w0, "| 可点词:", chips, "| 全部标签:", len(allchip))
        assert chips, "没有可点的同义词"

        # 2) 点第一个同义词
        syn = chips[0]
        page.click(".fc .synwrap .s"); page.wait_for_timeout(400)
        w1 = card_word(page)
        badge = page.inner_text(".fc .tierline")
        jb = page.inner_text("#jumpBack") if page.is_visible("#jumpBack") else "(无返回按钮)"
        print("跳转后:", w1, "| 徽标:", badge, "|", jb)
        assert w1.lower() == syn.lower(), (w1, syn)
        page.screenshot(path=SHOT + r"\20_syn_front.png")

        # 3) 翻开看点
        page.click("#fc"); page.wait_for_timeout(300)
        back = page.inner_text(".fc .back")[:160].replace("\n", " / ")
        n_syn2 = len(page.query_selector_all(".fc .synwrap .s"))
        page.screenshot(path=SHOT + r"\21_syn_back.png")
        print("同义词卡背面:", back)
        print("二级可点同义词数:", n_syn2)

        # 4) 再跳一层（若有可点）
        if n_syn2:
            page.click(".fc .synwrap .s"); page.wait_for_timeout(400)
            w2 = card_word(page)
            print("二级跳转:", w2, "|", page.inner_text("#jumpBack"))
            page.screenshot(path=SHOT + r"\22_syn2_front.png")
            # 返回一层
            page.click("#jumpBack"); page.wait_for_timeout(350)
            print("返回一层后:", card_word(page), "|", page.inner_text("#jumpBack") if page.is_visible("#jumpBack") else "(无)")
            assert card_word(page).lower() == syn.lower()

        # 5) 返回原词
        page.click("#jumpBack"); page.wait_for_timeout(350)
        print("返回后:", card_word(page), "| 返回按钮存在:", page.is_visible("#jumpBack"))
        assert card_word(page) == w0 and not page.is_visible("#jumpBack")

        # 6) 再跳一次，评分同义词卡（认识）→ 应回到原词
        page.click("#fc"); page.wait_for_timeout(300)
        page.click(".fc .synwrap .s"); page.wait_for_timeout(350)
        page.click("#fc"); page.wait_for_timeout(300)
        page.click(".rate .r2"); page.wait_for_timeout(350)
        print("给同义词卡评分后:", card_word(page))
        assert card_word(page) == w0
        page.click("#sheetClose"); page.wait_for_timeout(400)

        # 7) 词库内同义词路径：只留 rate 为未学（它的同义词 measure 在库内）
        page.evaluate("""() => {
          const W = window.__DATA__.words;
          const t = W.find(w => w.w === 'rate');
          const items = {};
          W.forEach(w => { if (w.id !== t.id) items[w.id] = { st: 3, due: '2099-01-01', reps: 2, last: '2026-12-22', wrong: 0 }; });
          localStorage.setItem('ielts_syn_v1', JSON.stringify({ v: 1, set: { nw: 15, np: 25 }, items: items, hist: {}, wrong: {} }));
        }""")
        page.reload(wait_until="load"); page.wait_for_timeout(600)
        page.click("#btnStartWord"); page.wait_for_timeout(500)
        print("定向卡:", card_word(page))
        page.click("#fc"); page.wait_for_timeout(300)
        page.click(".fc .synwrap .s[data-syn='measure']"); page.wait_for_timeout(400)
        print("库内同义词:", card_word(page), "| 徽标:", page.inner_text(".fc .tierline"), "|", page.inner_text("#jumpBack"))
        page.screenshot(path=SHOT + r"\23_bank_syn.png")
        assert card_word(page) == "measure"

        page.click("#sheetClose"); page.wait_for_timeout(300)

        # 8) 多级跳转：recognize -> acknowledge -> (词典同近义词) -> 再返回
        page.evaluate("""() => {
          const W = window.__DATA__.words;
          const t = W.find(w => w.w === 'recognize');
          const items = {};
          W.forEach(w => { if (w.id !== t.id) items[w.id] = { st: 3, due: '2099-01-01', reps: 2, last: '2026-12-22', wrong: 0 }; });
          localStorage.setItem('ielts_syn_v1', JSON.stringify({ v: 1, set: { nw: 15, np: 25 }, items: items, hist: {}, wrong: {} }));
        }""")
        page.reload(wait_until="load"); page.wait_for_timeout(600)
        page.click("#btnStartWord"); page.wait_for_timeout(500)
        print("定向卡2:", card_word(page))
        page.click("#fc"); page.wait_for_timeout(300)
        page.click(".fc .synwrap .s[data-syn='acknowledge']"); page.wait_for_timeout(400)
        print("一级跳转:", card_word(page), "|", page.inner_text("#jumpBack"))
        page.click("#fc"); page.wait_for_timeout(300)
        chips2 = page.eval_on_selector_all(".fc .synwrap .s", "els => els.map(e => e.getAttribute('data-syn'))")
        sds = page.eval_on_selector_all(".fc .synwrap .sd", "els => els.length")
        print("二级可点:", chips2, "| 不可点:", sds)
        page.screenshot(path=SHOT + r"\24_syn2_back.png")
        if chips2:
            page.click(".fc .synwrap .s"); page.wait_for_timeout(400)
            print("二级跳转:", card_word(page), "|", page.inner_text("#jumpBack"))
            page.click("#jumpBack"); page.wait_for_timeout(350)
            print("退回一级:", card_word(page), "|", page.inner_text("#jumpBack"))
        page.click("#jumpBack"); page.wait_for_timeout(350)
        print("退回原词:", card_word(page), "| 返回按钮:", page.is_visible("#jumpBack"))
        page.click("#sheetClose"); page.wait_for_timeout(300)

        print("errors:", errs[:5])
        br.close()
    print("ALL OK")


if __name__ == "__main__":
    main()
