"""한 화면 규칙 검사와 캡처.
  python check.py <주소> <결과 폴더> [크기,크기...] [쪽,쪽...]
장마다: 문서가 스크롤되지 않는지(document.scrollHeight<=innerHeight), 그 장이 넘치지 않는지, 줄여서 맞춘 장(data-z),
장 밖으로 나간 요소, 콘솔 오류, 실패한 요청을 본다. 결과는 report.json 과 장마다 png."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip("/"), Path(sys.argv[2])
SIZES = [tuple(map(int, s.split("x"))) for s in (sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else
         "1920x1080,1366x768,2560x1440,1440x900,1080x1920,390x844,1280x720,3440x1440").split(",")]
PAGES = (sys.argv[4] if len(sys.argv) > 4 else "index,work/cogi,work/triplinker,work/agent-office,work/wage-guard,work/omong,record").split(",")
EXE = r"C:/Users/USER/AppData/Local/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe"
PROBE = """(W) => {
  const u = deck.units[deck.i], r = u.getBoundingClientRect(), D = document.documentElement, bad = [];
  const box = document.querySelector('.deck').getBoundingClientRect();
  for (const e of u.querySelectorAll('*')) {
    const cs = getComputedStyle(e); if (cs.display === 'none' || cs.display === 'contents' || cs.visibility === 'hidden') continue;
    if (e.closest('svg') && e.tagName !== 'svg') continue;
    const hs = e.closest('.row.ph3'); if (hs && hs !== e && getComputedStyle(hs).overflowX === 'auto' && hs.scrollWidth > hs.clientWidth + 1) continue;   /* 옆으로 미는 띠 안은 일부러 밖에 둔 것 */
    const b = e.getBoundingClientRect(); if (!b.width || !b.height) continue;
    if (b.left < box.left - 1 || b.right > box.right + 1 || b.top < box.top - 1 || b.bottom > box.bottom + 1)
      bad.push(e.tagName + '.' + (e.className.baseVal ?? e.className) + ' ' + [b.left, b.top, b.right, b.bottom].map(Math.round).join(','));
  }
  let small = 1e9; for (const e of u.querySelectorAll('p,li,dd,dt,td,th,figcaption,span,a,b,h2,h3,h4,button')) { if (e.closest('svg') || !e.offsetParent) continue; small = Math.min(small, parseFloat(getComputedStyle(e).fontSize)) }
  for (const s of u.querySelectorAll('svg.dg')) { if (!s.getBoundingClientRect().width) continue; const k = s.getBoundingClientRect().width / s.viewBox.baseVal.width; for (const t of s.querySelectorAll('text')) small = Math.min(small, parseFloat(t.getAttribute('font-size')) * k) }
  const T = [...u.querySelectorAll('p,li,h1,h2,h3,h4,dt,dd,td,th,img,svg.dg,button,video')].filter(e => { if (e.closest('svg') && e.tagName !== 'svg') return false; const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden') return false; const b = e.getBoundingClientRect(); return b.width > 2 && b.height > 2 });
  const lap = [];
  for (let a = 0; a < T.length && lap.length < 4; a++) for (let b = a + 1; b < T.length; b++) {
    if (T[a].contains(T[b]) || T[b].contains(T[a])) continue;
    if (T[a].matches('.wf .play') || T[b].matches('.wf .play')) continue;   /* 영상 위 재생 단추는 일부러 겹침 */
    const cr = T[a].closest('.cover .row'); if (cr && cr === T[b].closest('.cover .row')) continue;   /* 표지는 창 앞에 휴대폰을 일부러 겹침 */
    const x = T[a].getBoundingClientRect(), y = T[b].getBoundingClientRect();
    if (Math.min(x.right, y.right) - Math.max(x.left, y.left) > 3 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > 3) { lap.push((T[a].textContent || T[a].tagName).trim().slice(0, 14) + ' × ' + (T[b].textContent || T[b].tagName).trim().slice(0, 14)); break }
  }
  const top = document.querySelector('.top'), tb = top.getBoundingClientRect();
  const topbad = top.scrollHeight > top.clientHeight + 1 || [...top.querySelectorAll('a,button')].some(e => { const b = e.getBoundingClientRect(); return b.width && (b.top < tb.top - 1 || b.bottom > tb.bottom + 1 || b.right > W + 1) });
  const bar = document.querySelector('.bar-b').getBoundingClientRect();
  const barbad = [...document.querySelectorAll('.bar-b button, .bar-b .steps a, .bar-b .cnt')].some(e => { const b = e.getBoundingClientRect(); return b.width && (b.left < bar.left - 1 || b.right > bar.right + 1 || b.right > W + 1 || b.left < -1 || e.scrollWidth > e.clientWidth + 1) });
  return { barbad, topbad, lap, doc: D.scrollHeight <= innerHeight && D.scrollWidth <= W && innerWidth <= W + 1, over: u.scrollHeight > u.clientHeight + 1 || u.scrollWidth > u.clientWidth + 1,
           z: u.dataset.z || null, bad: bad.slice(0, 6), small: Math.round(small * 10) / 10, id: (u.closest('.scr') || u).id,
           imgs: [...u.querySelectorAll('img')].filter(m => m.offsetParent && m.complete && !m.naturalWidth).map(m => m.src) }
}"""
rep, fails = {}, 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    for w, h in SIZES:
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, has_touch=w < 600, is_mobile=w < 600, service_workers="block")
        for name in PAGES:
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("requestfailed", lambda r: errs.append("요청 실패 " + r.url))
            pg.on("response", lambda r: errs.append(f"{r.status} {r.url}") if r.status >= 400 else None)
            pg.goto(f"{BASE}/{name}.html", wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            n = pg.evaluate("deck.n")
            d = OUT / f"{w}x{h}"
            d.mkdir(parents=True, exist_ok=True)
            rows = []
            for i in range(n):
                pg.evaluate(f"deck.go({i}, true)")
                pg.wait_for_timeout(1500 if i == 0 else 1250)   # 도식 그리기 움직임이 끝난 뒤
                pg.evaluate("Promise.all([...deck.units[deck.i].querySelectorAll('img')].map(m => m.complete ? 0 : new Promise(r => { m.onload = m.onerror = r })))")
                pg.evaluate("dispatchEvent(new Event('load'))")
                r = pg.evaluate(PROBE, w)
                r["i"] = i
                lim = 10.5 if w < 600 else round(10 * min(w / 1366, h / 768), 1) if w > h else 12   # 가장 작은 글자 한도(px)
                r["lim"] = lim
                ok = (r["doc"] and not r["over"] and not r["bad"] and not r["imgs"] and not r["lap"] and not r["topbad"] and not r["barbad"]
                      and (r["z"] is None or float(r["z"]) >= 0.9) and r["small"] >= lim)
                fails += not ok
                r["ok"] = ok
                rows.append(r)
                pg.screenshot(path=str(d / f"{name.replace('/', '_')}_{i + 1:02d}.png"))
            if errs:
                fails += 1
            rep[f"{w}x{h} {name}"] = dict(n=n, errors=errs[:5], rows=rows)
            bad = [f"{r['i'] + 1}:{r['id']}" + ("(넘침)" if r["over"] else "") + ("" if r["doc"] else "(문서 넘침)") + (f"(z={r['z']})" if r["z"] else "") + ("(밖)" if r["bad"] else "") + ("(그림)" if r["imgs"] else "") + ("(위 막대)" if r["topbad"] else "") + ("(아래 막대)" if r["barbad"] else "") + (f"(글자 {r['small']}<{r['lim']})" if r["small"] < r["lim"] else "") + (f"(겹침 {r['lap'][0]})" if r["lap"] else "") for r in rows if not r["ok"]]
            print(f"{w}x{h} {name}: {n}장, 가장 작은 글자 {min(r['small'] for r in rows)}px", "문제 " + " ".join(bad) if bad else "통과", ("오류 " + str(errs[:2])) if errs else "")
            pg.close()
        ctx.close()
    b.close()
(OUT / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
print("ONE_SCREEN_OK" if not fails else f"FAIL {fails}")
sys.exit(1 if fails else 0)
