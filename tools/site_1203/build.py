"""포트폴리오 사이트 12-03 판을 만든다. 결과는 정적 HTML(index.html, work/*.html, record.html)과 도식 SVG(assets/v3/d/).

돌리기:  E:/obsidian_box/ai-agents/.venv/Scripts/python.exe -X utf8 tools/site_1203/build.py
프로젝트 쪽 더하기: p_cogi.py 를 본떠 p_<이름>.py 를 만들고(PAGE 사전 하나), 아래 PROJECTS 에 모듈 이름을 한 줄 넣고 다시 돌린다.
"""
import importlib
import sys
from html import escape as E
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402

ROOT = kit.ROOT
PROJECTS = [m for m in ["p_cogi", "p_triplinker", "p_agent_office", "p_wage_guard", "p_omong", "p_tori"] if (Path(__file__).parent / (m + ".py")).exists()]   # 메인과 위 막대에 나오는 차례
from urllib.parse import quote
RESUME = "assets/" + quote("정상연_백엔드_신입_이력서.pdf")  # 공통_새판_1212밤 백엔드판 (12-13 총괄 결정)
PORTFOLIO = "assets/" + quote("정상연_백엔드_신입_포트폴리오.pdf")  # 공통_새판_1212밤 백엔드판
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231d1d1f'/%3E"
        "%3Ctext x='32' y='44' font-size='34' font-family='system-ui,sans-serif' font-weight='700' fill='%23fff' text-anchor='middle'%3EJ%3C/text%3E%3C/svg%3E")
HEAD_JS = ("<script>(function(d){d.classList.add('js');var f=false;try{f=localStorage.getItem('view')==='flow'}catch(e){}"
           "if(!f&&!matchMedia('(max-height:480px) and (orientation:landscape)').matches)d.classList.add('paged')})(document.documentElement)</script>")
ALLOW_RECORD = "<!-- deslop-allow wall-of-text: 경력과 교육은 이력서의 항목과 문장을 그대로 옮긴 표 -->\n"
ALLOW_AO = "<!-- deslop-allow wall-of-text: 표지의 구분, 맡은 일, 만든 방식, 기술 줄 표는 포트폴리오 PDF 표지와 같은 표. 기술 줄이 길어 90 단어를 넘김 -->\n"
ALLOW_WG = "<!-- deslop-allow wall-of-text: 표지의 구분, 기간, 맡은 일, 링크, 기술 줄 표는 포트폴리오 PDF 표지와 같은 표. 맡은 일이 클로드C 문장 표(계산 엔진 1~8단계)대로 길어 90 단어를 넘김 -->\n"
CHEV ='<svg viewBox="0 0 16 16" aria-hidden="true"><polyline points="{0}"/></svg>'


def shell(pg, pages, k):
    up = "../" if "/" in pg["file"] else ""
    prev = pages[k - 1] if k else None
    nxt = pages[k + 1] if k + 1 < len(pages) else None
    rel = lambda f: f if not up else (f.split("/")[1] if "/" in f else "../" + f)  # noqa: E731
    nav = "".join(f'<a href="{rel(p["file"])}" style="--lc:{p["c"]}"' + (' aria-current="page"' if p is pg else "") + f'><i></i>{p["nav"]}</a>'
                  for p in pages[1:])
    steps = "".join(f'<li><a href="#{s.id}" title="{E(s.name)}"><i></i><span>{E(s.name)}</span></a></li>' for s in pg["screens"])
    body = "".join(s.html for s in pg["screens"]).replace("@@/", up)
    d = (f' data-prev="{rel(prev["file"])}"' if prev else "") + (f' data-next="{rel(nxt["file"])}" data-next-name="{E(nxt["nav"])}"' if nxt else "")
    one = len(pg["screens"]) == 1
    tail = ((f'<a href="{(rel("index.html")[:-10] or "./")}">소개로</a>' if k else "") + (f'<a href="{rel(prev["file"])}">앞: {E(prev["nav"])}</a>' if prev and k > 1 else "")
            + (f'<a class="go" href="{rel(nxt["file"])}">다음: {E(nxt["nav"])}</a>' if nxt else ""))
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(pg["title"])}</title>
<meta name="description" content="{E(pg["desc"])}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{ICON}">
<link rel="preload" href="{up}assets/font/PretendardVariable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/font/pretendard.css">
<link rel="stylesheet" href="{up}assets/v3/site.css">
{HEAD_JS}
<!-- 이 파일은 tools/site_1203/build.py 가 만든다. 글은 tools/site_1203/{pg["mod"]}.py 에서 고친다 -->
<!-- deslop-allow dividers: 포트폴리오 PDF 의 줄 표(구분, 기간, 링크, 기술)와 같은 표 구성 -->
<!-- deslop-allow diagrams: 구조와 흐름을 그림으로 보여 주는 것이 이 사이트의 본문. 상자와 화살표는 실제 구조와 흐름을 옮긴 것 -->
<!-- deslop-allow all-caps: 한글은 대소문자가 없음, 걸린 글자는 PDF, AI, COGI 같은 약어와 이름 -->
<!-- deslop-allow tints: 전후 막대와 사례 출처 막대가 값의 종류를 색 단계로 나눠 보임 -->
<!-- deslop-allow bordered-boxes: span.phf 는 휴대폰 캡처를 두른 아이폰 틀(금속 테, 검은 베젤, 옆 버튼). 포트폴리오 PDF 와 같은 기기 틀이고 꾸밈 상자가 아님 -->
<!-- avoid-ai-design-ignore-file: K7 (포커스 표시는 assets/v3/site.css 의 :focus-visible 에 있음. 검사기는 HTML 만 읽어 못 봄) -->
{ALLOW_RECORD if pg["file"] == "record.html" else ""}{ALLOW_AO if pg["file"] == "work/agent-office.html" else ""}{ALLOW_WG if pg["file"] == "work/wage-guard.html" else ""}</head>
<body style="--c:{pg["c"]};--cs:{pg.get("cs", pg["c"])};--ct:{pg.get("ct", pg["c"])};--on:{pg.get("on", "#fff")}"{d}>
<a class="skip" href="#deck">본문으로 건너뛰기</a>
<header class="top">
  <a class="me" href="{(rel("index.html")[:-10] or "./")}"{' aria-current="page"' if k == 0 else ""}>정상연</a>
  <nav aria-label="프로젝트와 기록">{nav}</nav>
  <div class="docs">
    <button type="button" class="viewtoggle">스크롤로 보기</button>
    <a href="{up}{RESUME}" target="_blank" rel="noopener">이력서 PDF</a>
    <a href="{up}{PORTFOLIO}" target="_blank" rel="noopener">포트폴리오 PDF</a>
  </div>
</header>
<main id="deck" class="deck" tabindex="-1"><div class="track">
{body}
</div></main>
<nav class="next" aria-label="다른 쪽으로">{tail}</nav>
<footer class="bar-b">
  <button type="button" class="pv" aria-label="이전 화면">{CHEV.format("10,3 5,8 10,13")}</button>
  <ol class="steps"{' hidden' if one else ''} aria-label="{E(pg["nav"])} 화면">{steps}</ol>
  {'<p class="steps-none" style="flex:1"></p>' if one else ''}
  <p class="cnt" aria-hidden="true"></p>
  <button type="button" class="nx" aria-label="다음 화면"><span></span>{CHEV.format("6,3 11,8 6,13")}</button>
</footer>
<p class="live vh" aria-live="polite"></p>
<script src="{up}assets/v3/site.js" defer></script>
</body>
</html>
"""


def main():
    mods = [importlib.import_module(m) for m in PROJECTS]
    projects = []
    for m, name in zip(mods, PROJECTS):
        p = m.PAGE
        p["mod"] = name
        projects.append(p)
    home = importlib.import_module("p_home")
    pages = [home.home(projects)] + projects + [home.RECORD]
    pages[0]["mod"] = pages[-1]["mod"] = "p_home"
    for k, pg in enumerate(pages):
        out = ROOT / pg["file"]
        out.parent.mkdir(exist_ok=True)
        out.write_text(shell(pg, pages, k), encoding="utf-8", newline="\n")
        print(pg["file"], len(pg["screens"]), "장")
    dd = ROOT / "assets" / "v3" / "d"
    dd.mkdir(parents=True, exist_ok=True)
    for name, d in kit.DGS:
        p = next((x for x in pages if name.startswith(x.get("key", "?") + "-")), pages[0])
        st = dict(c=p["c"], cs=p.get("cs", p["c"]), on=p.get("on", "#fff"))
        (dd / f"{name}.svg").write_text(d.render(False, standalone=st), encoding="utf-8", newline="\n")
        (dd / f"{name}-v.svg").write_text(d.render(True, standalone=st), encoding="utf-8", newline="\n")
    keep = {f"{n}{v}.svg" for n, _ in kit.DGS for v in ("", "-v")}
    for f in dd.glob("*.svg"):
        if f.name not in keep:
            f.unlink()
    print("도식", len(kit.DGS), "장 (가로판, 세로판)")


if __name__ == "__main__":
    main()
