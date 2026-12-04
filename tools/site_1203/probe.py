"""한 장만 열어 값을 재거나 찍는다: probe.py <쪽> <가로x세로> <장 번호(0부터)> [js 식] [png]"""
import json
import sys
from playwright.sync_api import sync_playwright
EXE = r"C:/Users/USER/AppData/Local/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe"
page, size, i = sys.argv[1], sys.argv[2], int(sys.argv[3])
js = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
png = sys.argv[5] if len(sys.argv) > 5 else None
w, h = map(int, size.split("x"))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    pg = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 600, is_mobile=w < 600, service_workers="block").new_page()
    pg.goto(f"http://127.0.0.1:8791/{page}.html", wait_until="networkidle")
    pg.evaluate(f"deck.go({i}, true)")
    pg.wait_for_timeout(1300)
    if js:
        print(json.dumps(pg.evaluate(js), ensure_ascii=False, indent=1))
        pg.wait_for_timeout(1300)
    if png:
        pg.screenshot(path=png)
    b.close()
