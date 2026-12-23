# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
URL = "https://ielts-synonym-538.app.workbuddy.host/?sharecode=OHOXYPE3NG"
errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, headless=True)
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="zh-CN")
    page = ctx.new_page()
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.goto(URL, wait_until="networkidle", timeout=45000)
    page.wait_for_timeout(1200)
    print("title:", page.title())
    print("items:", page.evaluate("window.__DATA__ && [window.__DATA__.words.length, window.__DATA__.pairs.length]"))
    page.screenshot(path=r"F:/gaoqian/ielts-synonym-app/logs/shots/live_home.png")
    page.click("#btnStartWord"); page.wait_for_timeout(700)
    page.click("#fc"); page.wait_for_timeout(400)
    page.screenshot(path=r"F:/gaoqian/ielts-synonym-app/logs/shots/live_word.png")
    print("sheet:", page.inner_text("#sheetBody")[:60].replace("\n", " / "))
    print("errors:", errs[:5])
    br.close()
