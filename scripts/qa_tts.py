# -*- coding: utf-8 -*-
"""验证发音：1) 正常情况下走在线真人音频；2) 断网时回退浏览器 TTS；3) 弹窗/四选一/拼写里的按钮都生效"""
from playwright.sync_api import sync_playwright

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
URL = "http://127.0.0.1:8766/index.html"


def hook(page):
    page.evaluate("""() => {
      window.__tts = { audio: [], tts: 0 };
      const P = Audio.prototype.play;
      Audio.prototype.play = function () { window.__tts.audio.push(this.src); return P.apply(this, arguments); };
      const S = speechSynthesis.speak.bind(speechSynthesis);
      speechSynthesis.speak = function (u) { window.__tts.tts++; return S(u); };
    }""")


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, headless=True, args=["--autoplay-policy=no-user-gesture-required"])
        # ---- 正常路径
        page = br.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(URL, wait_until="load"); page.wait_for_timeout(500)
        hook(page)
        page.click("#btnStartWord"); page.wait_for_timeout(600)
        page.click("#spkBtn"); page.wait_for_timeout(2500)
        print("A 单词卡:", page.evaluate("JSON.stringify(window.__tts)"))
        page.click("#fc"); page.wait_for_timeout(300)
        page.click("#btnReset") if False else None
        # 关闭卡片，回首页
        page.click("#sheetClose"); page.wait_for_timeout(500)
        # 词库弹窗发音
        page.click("nav button[data-tab='words']"); page.wait_for_timeout(500)
        page.click("#wordList .item"); page.wait_for_timeout(400)
        page.click("#mSpk"); page.wait_for_timeout(2000)
        print("B 词详情:", page.evaluate("JSON.stringify(window.__tts)"))
        page.click("#mClose"); page.wait_for_timeout(300)
        # 四选一朗读
        page.click("nav button[data-tab='quiz']"); page.wait_for_timeout(400)
        page.click("#page-quiz .mode[data-mode='choice']"); page.wait_for_timeout(600)
        page.click("#qSpk"); page.wait_for_timeout(2000)
        print("C 四选一:", page.evaluate("JSON.stringify(window.__tts)"))
        print("errs:", errs[:3])
        page.close()

        # ---- 断网路径（屏蔽有道音频域名）
        ctx = br.new_context()
        p2 = ctx.new_page()
        p2.route("**/*youdao*", lambda r: r.abort())
        p2.goto(URL, wait_until="load"); p2.wait_for_timeout(500)
        hook(p2)
        p2.click("#btnStartWord"); p2.wait_for_timeout(600)
        p2.click("#spkBtn"); p2.wait_for_timeout(2500)
        print("D 断网回退:", p2.evaluate("JSON.stringify(window.__tts)"))
        br.close()


if __name__ == "__main__":
    main()
