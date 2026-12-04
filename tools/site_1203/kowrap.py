"""한국어 줄바꿈 검사(korean-line-break 스킬의 브라우저 함수)를 쪽마다 돌린다."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
EXE = r"C:/Users/USER/AppData/Local/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe"
SRC = Path(r"C:/Users/USER/.claude-desk/skills/korean-line-break/scripts/ko-wrap-audit.js").read_text(encoding="utf-8")
PAGES = ["index", "work/cogi", "work/triplinker", "work/agent-office", "work/wage-guard", "work/omong", "record"]
tot = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    for w, h in [(1440, 900), (390, 844), (1080, 1920)]:
        ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 600, is_mobile=w < 600, reduced_motion="reduce", service_workers="block")
        for name in PAGES:
            pg = ctx.new_page()
            pg.goto(f"http://127.0.0.1:8791/{name}.html", wait_until="networkidle")
            res = pg.evaluate(f"({SRC})({json.dumps({'root': '.track', 'ignore': 'svg'})})")
            if not tot:
                print("꼴:", {k: (type(v).__name__, len(v) if hasattr(v, '__len__') else v) for k, v in res.items()})
            for it in res.get("issues", []):
                key = (it.get("sev"), it.get("type"))
                tot.setdefault(key, []).append(f"{w} {name}: {str({k: v for k, v in it.items() if k not in ('type', 'sev')})[:170]}")
            pg.close()
        ctx.close()
    b.close()
for (sev, rule), v in sorted(tot.items(), key=lambda x: str(x[0])):
    print(sev, rule, len(v))
    for x in v[:6]:
        print("   ", x)
err = sum(len(v) for (sev, _), v in tot.items() if sev == "error")
print("KOWRAP_OK" if not err else f"FAIL {err}")
sys.exit(1 if err else 0)
