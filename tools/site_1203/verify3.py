"""12-04 최종 검사: 아이폰 틀, 창 판, 휴대폰 대체 그림, 소개 영상, 클로드C 사이트용 문장 표.
  python verify3.py [frame|phone|video|words|all]
끝에 묶음마다 <이름>_OK, 모두 맞으면 VERIFY3_ALL_OK. 하나라도 틀리면 exit 1."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "http://127.0.0.1:8791"
PAGES = ["index", "work/cogi", "work/triplinker", "work/agent-office", "work/wage-guard", "work/omong", "record"]
EXE = r"C:/Users/USER/AppData/Local/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe"
bad = []


def fail(group, msg):
    bad.append(group)
    print(f"  [{group}] {msg}")


def browser(fn):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE)
        try:
            fn(b)
        finally:
            b.close()


FRAME_JS = """() => {
  const out = { ph: [], win: [] };
  const u = deck.units[deck.i];
  for (const f of u.querySelectorAll('.phf')) {
    const r = f.getBoundingClientRect(); if (!r.width) continue;
    const cs = getComputedStyle(f), img = f.querySelector('img'), ir = img.getBoundingClientRect();
    const btn = [...f.querySelectorAll('i')].map(i => { const b = i.getBoundingClientRect(); return { l: i.className, w: b.width, h: b.height, x: b.left - r.left, top: (b.top - r.top) / r.height } });
    out.ph.push({ w: r.width, h: r.height, radius: parseFloat(cs.borderTopLeftRadius), border: parseFloat(cs.borderTopWidth), borderColor: cs.borderTopColor, bg: cs.backgroundColor,
      pad: parseFloat(cs.paddingLeft), imgRadius: parseFloat(getComputedStyle(img).borderTopLeftRadius), imgW: ir.width, imgH: ir.height, btn, inside: ir.left >= r.left && ir.right <= r.right + .6 && ir.top >= r.top && ir.bottom <= r.bottom + .6 });
  }
  for (const f of u.querySelectorAll('.wf')) {
    const r = f.getBoundingClientRect(); if (!r.width) continue;
    const cs = getComputedStyle(f), m = f.querySelector('img,video'), mr = m.getBoundingClientRect();
    out.win.push({ w: r.width, h: r.height, radius: parseFloat(cs.borderTopLeftRadius), pad: parseFloat(cs.paddingLeft), bg: cs.backgroundColor, tag: m.tagName,
      mRadius: parseFloat(getComputedStyle(m).borderTopLeftRadius), inside: mr.left >= r.left && mr.right <= r.right + .6 && mr.bottom <= r.bottom + .6, hidden: getComputedStyle(f.closest('figure')).display === 'none' });
  }
  return out;
}"""


def frame():
    """모든 휴대폰 그림이 아이폰 틀이고(버튼 넷, 모서리 0.15, 금속 테, 검은 베젤) 창 캡처가 옅은 판 틀인지. 세 크기에서 비율이 같은지"""
    def run(b):
        ratios = {}
        n_ph = n_win = 0
        for w, h in [(1920, 1080), (1366, 768), (390, 844)]:
            ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 600, is_mobile=w < 600, service_workers="block")
            for name in PAGES:
                pg = ctx.new_page()
                pg.goto(f"{BASE}/{name}.html", wait_until="networkidle")
                raw = len(pg.query_selector_all("figure.ph"))
                if raw != len(pg.query_selector_all("figure.ph .phf")):
                    fail("frame", f"{name}: 틀 없는 휴대폰 그림 {raw - len(pg.query_selector_all('figure.ph .phf'))}개")
                if len(pg.query_selector_all("figure.win")) != len(pg.query_selector_all("figure.win .wf")):
                    fail("frame", f"{name}: 판 없는 창 캡처")
                for i in range(pg.evaluate("deck.n")):
                    pg.evaluate(f"deck.go({i}, true)")
                    pg.wait_for_timeout(120)
                    r = pg.evaluate(FRAME_JS)
                    for k, f in enumerate(r["ph"]):
                        n_ph += 1
                        where = f"{w}x{h} {name} {i + 1}장 휴대폰{k + 1}"
                        if abs(f["radius"] - f["w"] * .15) > 1:
                            fail("frame", f"{where}: 모서리 {f['radius']:.1f} != 너비 {f['w']:.0f} x 0.15")
                        if abs(f["imgRadius"] - (f["radius"] - f["pad"] - f["border"])) > 1:
                            fail("frame", f"{where}: 그림 모서리 {f['imgRadius']:.1f} (틀 {f['radius']:.1f}, 베젤 {f['pad']:.1f}, 테 {f['border']:.1f})")
                        if f["bg"] != "rgb(11, 11, 12)" or f["borderColor"] != "rgb(58, 58, 63)" or f["border"] < 1.5 or f["pad"] < 4:
                            fail("frame", f"{where}: 베젤이나 테가 다름 {f['bg']} {f['borderColor']} 테 {f['border']} 베젤 {f['pad']}")
                        L = [x for x in f["btn"] if x["l"] == "l"]
                        R = [x for x in f["btn"] if x["l"] == "r"]
                        if len(L) != 3 or len(R) != 1 or any(x["x"] >= 0 for x in L) or any(x["x"] <= f["w"] - 6 for x in R) or any(x["h"] < 2 for x in f["btn"]):
                            fail("frame", f"{where}: 옆 버튼 {len(L)}+{len(R)} {f['btn']}")
                        if not f["inside"]:
                            fail("frame", f"{where}: 그림이 틀 밖으로 나감")
                        ratios.setdefault((name, i, k), []).append((f["pad"] / f["w"], f["radius"] / f["w"]))
                    for k, f in enumerate(r["win"]):
                        if f["hidden"]:
                            continue
                        n_win += 1
                        where = f"{w}x{h} {name} {i + 1}장 창{k + 1}"
                        if f["bg"] != "rgb(242, 242, 244)" or f["pad"] < 6 or f["radius"] < 6 or f["mRadius"] < 4 or f["mRadius"] >= f["radius"]:
                            fail("frame", f"{where}: 판 꼴이 다름 {f}")
                        if not f["inside"]:
                            fail("frame", f"{where}: 캡처가 판 밖으로 나감")
                pg.close()
            ctx.close()
        for key, rs in ratios.items():
            if len(rs) > 1 and max(abs(a[1] - b[1]) for a in rs for b in rs) > .005:
                fail("frame", f"{key}: 크기마다 모서리 비율이 다름 {rs}")
        print(f"  휴대폰 틀 {n_ph}개, 창 판 {n_win}개 확인")
        if n_ph < 30 or n_win < 60:
            fail("frame", f"확인한 틀이 너무 적음 {n_ph} {n_win}")
    browser(run)


def phone():
    """휴대폰(390)에서 월급지킴이 화면 장은 휴대폰 캡처(아이폰 틀)를 보이고 창 캡처는 숨긴다. 데스크톱은 그 반대"""
    def run(b):
        for w, h, want in [(390, 844, "ph"), (1440, 900, "win")]:
            ctx = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 600, is_mobile=w < 600, service_workers="block")
            pg = ctx.new_page()
            pg.goto(f"{BASE}/work/wage-guard.html#screens", wait_until="networkidle")
            pg.wait_for_timeout(200)
            r = pg.evaluate("""() => { const u = deck.units[deck.i]; const p = [...u.querySelectorAll('[data-sw-p]')].find(e => !e.hidden);
              const vis = s => [...p.querySelectorAll(s)].filter(e => e.getBoundingClientRect().width > 0).length;
              return { ph: vis('figure.ph'), win: vis('figure.win'), alt2: p.classList.contains('alt2'), n: u.querySelectorAll('.alt2').length } }""")
            if not r["alt2"] or r["n"] < 9:
                fail("phone", f"{w}: 대체 그림 칸이 없음 {r}")
            if want == "ph" and (r["ph"] != 1 or r["win"] != 0):
                fail("phone", f"{w}: 휴대폰 캡처가 아니라 {r}")
            if want == "win" and (r["win"] != 1 or r["ph"] != 0):
                fail("phone", f"{w}: 창 캡처가 아니라 {r}")
            ctx.close()
    browser(run)


def video():
    """COGI 와 TripLinker 화면 장에 소개 영상이 들어 있고 파일이 있다"""
    for pg, src in [("work/cogi", "assets/cogi.mp4"), ("work/triplinker", "assets/triplinker-intro.mp4")]:
        html = (ROOT / f"{pg}.html").read_text(encoding="utf-8")
        m = re.search(r'<section class="scr gal" id="screens".*?</section>', html, re.S)
        if not m or f'<source src="../{src}"' not in m.group(0) or "<video" not in m.group(0):
            fail("video", f"{pg}: 화면 장에 영상 없음")
        if not (ROOT / src).exists():
            fail("video", f"{src} 없음")


MUST = {   # 클로드C 최최최종_1204 끝.md 「사이트용 문장 표」
    "index": ["틀리면 안 되는 금액과 장소는 AI가 아니라 서버가 정하게 만드는 개발자입니다.",
              "임금체불 계산 서비스에서는 금액은 계산 엔진만 내놓게 했고, 여행 일정 서비스에서는 AI가 있지도 않은 장소를 지어내서 장소 후보를 카카오 검색 결과에서만 모으게 바꿨습니다."],
    "record": ["Spring AI로 RAG, Tool Calling, MCP 서버와 클라이언트 실습", "2025.04~2025.10", "2026.10~2026.11", "2024.03~2024.12", "2026.08~2026.09"],
    "work/cogi": ["그래서 AI가 PR을 리뷰하게 하고 같은 지적이 3번 이상 쌓이면 약점으로 묶어", "2026.07~2026.08", "AI가 PR을 리뷰"],
    "work/triplinker": ["주소의 번호를 바꿔 보내는 테스트를 먼저 만들었습니다. 고치기 전에는 열리고 고친 뒤에는 막힙니다.", "2026.05~2026.06"],
    "work/agent-office": ["2026.10~2026.12", "화면에서 눌러 본 기능만 끝난 일로 침", "작업 기록에서 찾아 근거와 함께 답합니다", "라이브러리 없이 따로 구현", "63MB에서 24MB로",
                          "받아 둔 스킬을 분류별로 자동 정돈합니다. 자주 쓰는 것이 맨 위에 옵니다.", "한 일과 회의 결론을 한 장으로 봅니다. 매일 메일로도 옵니다."],
    "work/wage-guard": ["계산 엔진이 내고 AI는 내지 않습니다", "계산 엔진은 팀원이 만들었고, 사례를 21개로 늘리면서 찾은 틀린 계산 세 곳은 제가 고쳤습니다.", "2026.10~2026.11", "https://wage-guard.n-e.kr"],
    "work/omong": ["대회 취지대로 화면과 기능은 AI 도구로 만듦. 사진 인식 모델에는 적힌 글자만 읽고 모르면 비우라는 조건을 줌", "2026.06.30~2026.07.03"],
}
NEVER = ["Spring AI와 LangChain으로", "쌓아만 두던 것을 찾아 쓰고", "제가 틀린 계산 세 곳을 찾아 고쳤습니다", "직접 짬", "AI를 쓰는 게 좋아서", "AI 코드 리뷰</text>", "npm audit, OSV", "AI API 연동",
         "2026.10~11<", "2026.07~08<", "2026.05~06<", "2026.06.30~07.03", "AI 기능이 들어간 서비스를 만드는 개발자입니다"]


def words():
    """클로드C 표의 문장이 들어 있고 쓰지 말라는 문장이 없다"""
    assert "AI 코드 리뷰</text>" in "<text>AI 코드 리뷰</text>", "검사가 잡아야 할 것을 못 잡음"
    for pg in PAGES:
        html = (ROOT / f"{pg}.html").read_text(encoding="utf-8")
        for m in MUST.get(pg, []):
            if m not in html:
                fail("words", f"{pg}: 없음 {m[:50]}")
        for n in NEVER:
            if n in html:
                fail("words", f"{pg}: 쓰지 말 문장 {n}")


GROUPS = dict(frame=frame, phone=phone, video=video, words=words)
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
    print("VERIFY3_ALL_OK")
