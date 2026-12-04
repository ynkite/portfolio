"""고른 장만 찍는다: shots.py <가로x세로> <결과 폴더> <쪽#화면id[@고르기 단추 번호]> ..."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
EXE = r"C:/Users/USER/AppData/Local/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe"
w, h = map(int, sys.argv[1].split("x"))
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 600, is_mobile=w < 600, service_workers="block")
    for spec in sys.argv[3:]:
        page, _, rest = spec.partition("#")
        sid, _, sw = rest.partition("@")
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:8791/{page}.html", wait_until="networkidle")
        idx = [k for k in range(pg.evaluate("deck.n")) if pg.evaluate(f"(deck.units[{k}].closest('.scr')||deck.units[{k}]).id") == sid] if sid else [0]
        for n, k in enumerate(idx):
            pg.evaluate(f"deck.go({k}, true)")
            if sw:
                pg.evaluate(f"(() => {{ const x = deck.units[deck.i].querySelectorAll('[data-sw-b]')[{sw}]; if (x) x.click() }})()")
            pg.wait_for_timeout(1400)
            f = out / f"{page.replace('/', '_')}_{sid or 'top'}{'_' + sw if sw else ''}{'_' + str(n + 1) if len(idx) > 1 else ''}.png"
            pg.screenshot(path=str(f))
            print(f, pg.evaluate("deck.units[deck.i].dataset.z || ''"))
        pg.close()
    b.close()
