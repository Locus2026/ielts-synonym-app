# -*- coding: utf-8 -*-
import segno, sys
url = sys.argv[1] if len(sys.argv) > 1 else "https://ielts-synonym-538.app.workbuddy.host/?sharecode=OHOXYPE3NG"
qr = segno.make(url, error="h")
qr.save(r"F:/gaoqian/ielts-synonym-app/二维码_扫码刷题.png", scale=12, border=3,
        dark="#2a1a5e", light="#ffffff")
print("saved", len(url), "chars")
