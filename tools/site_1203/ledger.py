"""내용 원장: 앞 판(커밋 OLD)의 보이는 글 조각이 새 판에 모두 있는지. 장 수가 줄었는지. 모든 장이 아래 막대에서 한 번에 닿는지.
빠진 조각은 ledger_allow.txt 에 「조각 앞부분 | 까닭」 으로 적어야 통과한다(까닭이 비면 안 됨). 모두 맞으면 LEDGER_OK."""
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD = "59050bb"          # 12-04 오후 판(62장)
PAGES = ["index", "work/cogi", "work/triplinker", "work/agent-office", "work/wage-guard", "work/omong", "record"]
ALLOW = Path(__file__).with_name("ledger_allow.txt")
bad = []


class T(HTMLParser):
    def __init__(s):
        super().__init__()
        s.out, s.skip, s.body = [], 0, False

    def handle_starttag(s, tag, attrs):
        if tag == "body":
            s.body = True
        if tag in ("script", "style", "title", "head"):
            s.skip += 1

    def handle_endtag(s, tag):
        if tag in ("script", "style", "title", "head"):
            s.skip -= 1

    def handle_data(s, d):
        if s.body and s.skip <= 0:
            d = re.sub(r"\s+", " ", d).strip()
            if d:
                s.out.append(d)


def chunks(html):
    p = T()
    p.feed(html)
    return p.out


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def main():
    old_pages = {pg: subprocess.run(["git", "show", f"{OLD}:{pg}.html"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout for pg in PAGES}
    new_pages = {pg: (ROOT / f"{pg}.html").read_text(encoding="utf-8") for pg in PAGES}
    assert all(old_pages.values()), "옛 판을 git 에서 읽지 못함"
    new_text = norm(" ".join(c for pg in PAGES for c in chunks(new_pages[pg])))
    allow = []
    for ln in ALLOW.read_text(encoding="utf-8").splitlines() if ALLOW.exists() else []:
        if ln.strip() and not ln.startswith("#"):
            k, _, why = ln.partition("|")
            if not why.strip():
                bad.append(f"허용 줄에 까닭 없음: {ln[:60]}")
            allow.append(norm(k))
    assert "3번 이상 같은 지적이면 약점" in new_text and "이 문장은 사이트에 없음 12-04b" not in new_text, "검사가 헛도는지 확인"
    n_old = n_miss = n_allowed = 0
    for pg in PAGES:
        for c in chunks(old_pages[pg]):
            if len(c) < 6 or re.fullmatch(r"[\d.,~%: /()x+×÷=-]+", c):
                continue
            n_old += 1
            if norm(c) in new_text:
                continue
            if any(a and a in norm(c) for a in allow):
                n_allowed += 1
                continue
            n_miss += 1
            if n_miss <= 60:
                print(f"  빠짐 [{pg}] {c[:120]}")
    if n_miss:
        bad.append(f"옛 글 조각 {n_miss}개가 새 판에 없음(허용 {n_allowed})")
    print(f"  옛 글 조각 {n_old}개 가운데 허용 {n_allowed}개, 나머지는 새 판에 있음" if not n_miss else f"  옛 글 조각 {n_old}개")

    old_n = sum(len(re.findall(r'<section class="scr', h)) for h in old_pages.values())
    new_n = sum(len(re.findall(r'<section class="scr', h)) for h in new_pages.values())
    print(f"  장 수 {old_n} -> {new_n}")
    if new_n >= old_n:
        bad.append(f"장 수가 줄지 않음 {old_n} -> {new_n}")
    for pg, h in new_pages.items():
        ids = re.findall(r'<section class="scr[^"]*" id="([^"]+)"', h)
        steps = re.findall(r'<ol class="steps"[^>]*>(.*?)</ol>', h, re.S)
        hrefs = re.findall(r'href="#([^"]+)"', steps[0]) if steps else []
        for i in ids:
            if i not in hrefs:
                bad.append(f"{pg}: 장 {i} 가 아래 막대에 없음")
    home = new_pages["index"]
    for pg in PAGES[1:]:
        if f'href="{pg}.html"' not in home:
            bad.append(f"index.html 에 {pg} 로 들어가는 줄이 없음")
    for b in bad:
        print(" ", b)
    print("LEDGER_OK" if not bad else "LEDGER_FAIL")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
