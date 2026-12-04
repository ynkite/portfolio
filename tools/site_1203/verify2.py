"""한 화면 검사(check.py) 밖의 검증. 묶음 이름을 주면 그 묶음만 돈다.
  python verify2.py <links|text|pdf|nav|motion|nojs|axe|all>
끝에 묶음마다 <이름>_OK 를 찍는다. 하나라도 틀리면 exit 1."""
import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
OFFICE = ROOT.parents[1]
BASE = "http://127.0.0.1:8791"
PAGES = ["index", "work/cogi", "work/triplinker", "work/agent-office", "work/wage-guard", "work/omong", "record"]
EXE = r"C:/Users/USER/AppData/Local/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe"
AXE = OFFICE / "참고/스킬받기/1120/agent-browser/cli/src/native/a11y/axe.min.js"
bad = []


def fail(group, msg):
    bad.append(group)
    print(f"  [{group}] {msg}")


def links():
    """안쪽 링크, 그림, 영상, 글꼴, 닻(#id)이 모두 있는지"""
    n = 0
    for pg in PAGES:
        f = ROOT / f"{pg}.html"
        html = f.read_text(encoding="utf-8")
        for attr, url in re.findall(r'\b(href|src|poster)="([^"]+)"', html):
            if url.startswith(("http", "mailto:", "tel:", "data:")):
                continue
            u = urlsplit(url)
            target = (f.parent / unquote(u.path)).resolve() if u.path else f
            n += 1
            if not target.exists():
                fail("links", f"{pg}: 없는 파일 {url}")
            elif u.fragment and target.suffix == ".html" and f'id="{unquote(u.fragment)}"' not in target.read_text(encoding="utf-8"):
                fail("links", f"{pg}: 없는 닻 {url}")
    print(f"  안쪽 링크와 자원 {n}개 확인")


def text():
    """나가면 안 되는 글자와 주소"""
    emoji = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2190-\u21FF]")
    assert re.findall("[\u300C\u300D\u300E\u300F]", "\uAC00\u300C\uB098") and re.findall("\u2014|\u2013", "\uAC00 \u2014 \uB098") and emoji.search("\uAC00 \u2192 \uB098") and emoji.search("\U0001F600"), "\uAC80\uC0AC\uAC00 \uC7A1\uC544\uC57C \uD560 \uAC83\uC744 \uBABB \uC7A1\uC74C"
    for pg in PAGES:
        html = (ROOT / f"{pg}.html").read_text(encoding="utf-8")
        body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S)
        vis = re.sub(r"<[^>]+>", " ", body)
        for pat, why in [("[「」『』]", "낫표"), ("—|–", "줄표"), ("·", "가운뎃점")]:   # 월급지킴이 서비스 주소는 12-04 클로드C 표대로 넣음(대표가 서버를 켜 둘 것)
            m = re.findall(pat, vis)
            if m:
                fail("text", f"{pg}: {why} {len(m)}곳")
        if emoji.search(vis):
            fail("text", f"{pg}: 이모지나 화살표 글자 {emoji.findall(vis)[:5]}")
        if "lorem" in vis.lower() or "TODO" in vis:
            fail("text", f"{pg}: 채우다 만 글")


def pdf():
    """오른쪽 위 PDF 가 클로드C 최최최종_1204 판과 같은 파일인지"""
    from urllib.parse import quote
    src = OFFICE / "참고/지원_1112/고르기_1123/최종/최최최종_1204"
    md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()  # noqa: E731
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for a in ["정상연_AI 에이전트 개발_신입_이력서_공통.pdf", "정상연_AI 에이전트 개발_신입_포트폴리오_공통.pdf"]:
        if not (ROOT / "assets" / a).exists() or md5(src / a) != md5(ROOT / "assets" / a):
            fail("pdf", f"assets/{a} 가 최최최종_1204 의 파일과 다름")
        if "assets/" + quote(a) not in html:
            fail("pdf", f"index.html 에 {a} 링크 없음")
    for old in ["assets/이력서_정상연.pdf", "assets/포트폴리오_정상연.pdf"]:
        if (ROOT / old).exists():
            fail("pdf", f"옛 파일 {old} 가 남아 있음")
    if "cert-miraenaeil.jpg" not in (ROOT / "record.html").read_text(encoding="utf-8"):
        fail("pdf", "record.html 에 수료증 그림 없음")


def browser(fn):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE)
        try:
            fn(b)
        finally:
            b.close()


def nav():
    """넘김: 키보드, 휠, 밀기, 점, 앞뒤 단추, 쪽 사이 이어 넘기기"""
    def run(b):
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
        pg = ctx.new_page()
        # 첫 화면의 프로젝트 줄 -> 그 프로젝트로 들어감 -> 뒤로 가기 -> 첫 화면
        pg.goto(f"{BASE}/index.html", wait_until="networkidle")
        if pg.evaluate("document.querySelectorAll('.plist a').length") != 6:
            fail("nav", "첫 화면의 프로젝트 줄이 여섯이 아님")
        pg.click(".plist li:nth-child(2) a")
        pg.wait_for_url("**/work/triplinker.html", timeout=5000)
        pg.wait_for_load_state("networkidle")
        pg.go_back()
        pg.wait_for_url("**/index.html", timeout=5000)
        # #주소로 그 장이 바로 열림
        pg.goto(f"{BASE}/work/cogi.html#bug", wait_until="networkidle")
        pg.wait_for_timeout(200)
        if pg.evaluate("deck.units[deck.i].id") != "bug":
            fail("nav", f"#bug 로 열면 그 장이어야 함: {pg.evaluate('deck.units[deck.i].id')}")
        pg.goto(f"{BASE}/record.html#certificate", wait_until="networkidle")
        pg.wait_for_timeout(200)
        if pg.evaluate("deck.units[deck.i].id") != "awards":
            fail("nav", "#certificate 로 열면 수상과 자격증 장이어야 함")
        pg.goto(f"{BASE}/work/cogi.html", wait_until="networkidle")
        at = lambda: pg.evaluate("deck.i")  # noqa: E731
        n = pg.evaluate("deck.n")
        for key, want in [("ArrowRight", 1), ("PageDown", 2), ("ArrowDown", 3), (" ", 4), ("ArrowLeft", 3), ("PageUp", 2), ("ArrowUp", 1), ("End", n - 1), ("Home", 0)]:
            pg.keyboard.press(key)
            pg.wait_for_timeout(120)
            if at() != want:
                fail("nav", f"키 {key!r}: {at()} (바라는 값 {want})")
        pg.mouse.move(700, 450)
        pg.mouse.wheel(0, 120)
        pg.wait_for_timeout(200)
        pg.mouse.wheel(0, 40)      # 관성으로 이어지는 작은 값은 넘기지 않는다
        pg.mouse.wheel(0, 12)
        pg.wait_for_timeout(900)
        if at() != 1:
            fail("nav", f"휠 한 번에 {at()}장 넘어감")
        pg.mouse.wheel(0, -120)
        pg.wait_for_timeout(900)
        if at() != 0:
            fail("nav", f"휠 위로: {at()}")
        pg.click(".steps li:nth-child(4) a")
        pg.wait_for_timeout(200)
        if at() != 3 or not pg.url.endswith("#" + pg.evaluate("deck.units[3].id")):
            fail("nav", f"점 눌러 이동: {at()} {pg.url}")
        pg.click(".bar-b .pv")
        pg.click(".bar-b .nx")
        pg.click(".bar-b .nx")
        pg.wait_for_timeout(200)
        if at() != 4:
            fail("nav", f"앞뒤 단추: {at()}")
        pg.keyboard.press("End")
        pg.keyboard.press("ArrowRight")     # 마지막 장에서 다음 → 다음 쪽 첫 장
        pg.wait_for_url("**/work/triplinker.html", timeout=5000)
        pg.wait_for_load_state("networkidle")
        pg.keyboard.press("ArrowLeft")      # 첫 장에서 이전 → 앞 쪽 마지막 장
        pg.wait_for_url("**/work/cogi.html*", timeout=5000)
        pg.wait_for_load_state("networkidle")
        pg.wait_for_timeout(300)
        if pg.evaluate("deck.i") != pg.evaluate("deck.n") - 1:
            fail("nav", "앞 쪽으로 돌아가면 마지막 장이어야 함")
        if pg.evaluate("document.documentElement.scrollHeight > innerHeight"):
            fail("nav", "문서가 스크롤됨")
        # 이어서 보기
        pg.click(".viewtoggle")
        pg.wait_for_timeout(300)
        if pg.evaluate("document.documentElement.classList.contains('paged') || document.documentElement.scrollHeight <= innerHeight"):
            fail("nav", "이어서 보기에서 스크롤 문서가 되지 않음")
        pg.click(".viewtoggle")
        pg.wait_for_timeout(300)
        if not pg.evaluate("document.documentElement.classList.contains('paged')"):
            fail("nav", "한 장씩 보기로 돌아오지 않음")
        ctx.close()
        # 휴대폰: 스크롤 문서. 장마다 제목, 그림, 글이 세로로 이어지고 쪽 끝에 다음 프로젝트 링크가 있다
        ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, service_workers="block")
        pg = ctx.new_page()
        pg.goto(f"{BASE}/work/omong.html", wait_until="networkidle")
        r = pg.evaluate("""() => ({ paged: deck.paged, h: document.documentElement.scrollHeight, w: document.documentElement.scrollWidth, inner: innerHeight,
          scr: document.querySelectorAll('.scr').length, bar: getComputedStyle(document.querySelector('.bar-b')).display, toggle: document.querySelector('.viewtoggle').hidden,
          next: document.querySelector('.next a.go')?.getAttribute('href') })""")
        if r["paged"] or r["h"] <= r["inner"] * 3 or r["w"] > 390 or r["bar"] != "none" or not r["toggle"] or r["next"] != "../record.html":
            fail("nav", f"휴대폰이 스크롤 문서가 아님: {r}")
        pg.click(".next a.go")
        pg.wait_for_url("**/record.html", timeout=5000)
        pg.goto(f"{BASE}/work/cogi.html#bug", wait_until="networkidle")
        pg.wait_for_timeout(300)
        top = pg.evaluate("document.getElementById('bug').getBoundingClientRect().top")
        if not -2 <= top <= 60:
            fail("nav", f"휴대폰에서 #bug 가 화면 위에 오지 않음 {top}")
        ctx.close()
    browser(run)


def motion():
    """움직임 줄이기를 켠 사람에게는 도식이 처음부터 다 보이고 넘김에 움직임이 없다"""
    def run(b):
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", service_workers="block")
        pg = ctx.new_page()
        pg.goto(f"{BASE}/work/triplinker.html#problem", wait_until="networkidle")
        r = pg.evaluate("""() => { const u = deck.units[deck.i], g = [...u.querySelectorAll('svg.dg .b, svg.dg .e')].filter(e => e.getBoundingClientRect().width);
          return { n: g.length, hidden: g.filter(e => getComputedStyle(e).opacity !== '1').length, anim: g.filter(e => getComputedStyle(e).animationName !== 'none').length,
                   tr: getComputedStyle(document.querySelector('.track')).transitionDuration } }""")
        if not r["n"] or r["hidden"] or r["anim"] or r["tr"] not in ("0s", "0.00001s", "1e-05s"):
            fail("motion", f"움직임 줄이기: {r}")
        ctx.close()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
        pg = ctx.new_page()
        pg.goto(f"{BASE}/work/triplinker.html#problem", wait_until="networkidle")
        r2 = pg.evaluate("[...deck.units[deck.i].querySelectorAll('svg.dg .b')].filter(e => getComputedStyle(e).animationName !== 'none').length")
        if not r2:
            fail("motion", "보통 설정에서 도식 그리기 움직임이 없음(검사가 헛도는지 확인)")
        ctx.close()
    browser(run)


def nojs():
    """JS 가 꺼져 있으면 보통 스크롤 문서로 다 읽힌다"""
    def run(b):
        ctx = b.new_context(viewport={"width": 1280, "height": 800}, java_script_enabled=False, service_workers="block")
        pg = ctx.new_page()
        for name in ["index", "work/wage-guard"]:
            pg.goto(f"{BASE}/{name}.html", wait_until="networkidle")
            h = pg.locator("html").evaluate("e => [e.scrollHeight, e.classList.contains('paged'), [...document.querySelectorAll('.scr')].filter(s => s.getBoundingClientRect().height < 40).length, document.querySelectorAll('.dg-h').length]") if False else None
            box = pg.locator("body").bounding_box()
            scr = pg.locator(".scr").count()
            vis = sum(1 for k in range(scr) if (pg.locator(".scr").nth(k).bounding_box() or {"height": 0})["height"] > 40)
            if box["height"] <= 800 * (1 if name == "index" else 3) or vis != scr:
                fail("nojs", f"{name}: 높이 {box['height']}, 보이는 화면 {vis}/{scr}")
        ctx.close()
    browser(run)


def axe():
    """axe-core 로 장마다 접근성 규칙(대비 AA 포함)을 본다"""
    src = AXE.read_text(encoding="utf-8")

    seen = {}

    def run(b):
        total = 0
        for w, h in [(1440, 900), (390, 844)]:
            ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 600, is_mobile=w < 600, reduced_motion="reduce", service_workers="block")
            for name in PAGES:
                pg = ctx.new_page()
                pg.goto(f"{BASE}/{name}.html", wait_until="networkidle")
                pg.add_script_tag(content=src)
                paged = pg.evaluate("deck.paged")
                for i in range(pg.evaluate("deck.n") if paged else 1):
                    if paged:
                        pg.evaluate(f"deck.go({i}, true)")
                    pg.wait_for_timeout(150)
                    res = pg.evaluate("""async () => { const u = deck.paged ? deck.units[deck.i] : document.body;
                      const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }, rules: { 'scrollable-region-focusable': { enabled: false } } });
                      return r.violations.map(v => ({ id: v.id, n: v.nodes.filter(x => { const e = document.querySelector(x.target[0]); return !e || !e.closest('.scr,.part') || u.contains(e) || e.contains(u) }).map(x => x.target[0] + ' ' + (x.any[0]?.message || '').slice(0, 90)) })).filter(v => v.n.length) }""")
                    total += 1
                    for v in res:
                        key = (w, name, v["id"])
                        seen[key] = seen.get(key, 0) + 1
                        if seen[key] == 1:   # 같은 쪽의 같은 규칙은 한 번만 자세히
                            fail("axe", f"{w}x{h} {name} {i + 1}장 {v['id']}: {[x[:110] for x in v['n'][:2]]}")
                pg.close()
            ctx.close()
        print(f"  axe {total}장 확인", {f"{k[0]} {k[1]} {k[2]}": n for k, n in seen.items()} or "")
    browser(run)


GROUPS = dict(links=links, text=text, pdf=pdf, nav=nav, motion=motion, nojs=nojs, axe=axe)
want = sys.argv[1:] or ["all"]
for g, fn in GROUPS.items():
    if "all" in want or g in want:
        print(g)
        fn()
        if g not in bad:
            print(f"{g.upper()}_OK")
if bad:
    print("FAIL", sorted(set(bad)))
    sys.exit(1)
if "all" in want:
    print("VERIFY2_ALL_OK")
