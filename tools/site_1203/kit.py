"""화면 부품. 내용 파일(p_*.py)이 이 함수들로 화면을 짠다. 그림 경로의 @@/ 는 쪽 위치에 맞춰 build.py 가 바꾼다."""
from html import escape as E
from pathlib import Path
from PIL import Image
from dg import D, Seq, Line, Bars, flow  # noqa: F401  (내용 파일이 kit 에서 가져다 씀)

ROOT = Path(__file__).resolve().parents[2]            # 저장소 맨 위
OFFICE = ROOT.parents[1]                               # E:\obsidian_box\ai-agents
IMG = ROOT / "assets" / "v3" / "img"
IMG.mkdir(parents=True, exist_ok=True)
DGS = []                                               # (이름, D) 파일로도 내보낼 도식


class Scr:
    def __init__(s, id, name, html):
        s.id, s.name, s.html = id, name, html


def hd(title, lead=None):
    return f'<header class="hd"><h2>{title}</h2>' + (f"<p>{lead}</p>" if lead else "") + "</header>"


def part(*content, hd=None, cls=""):
    return (hd or "", f'<div class="pc{" " + cls if cls else ""}">' + "".join(content) + "</div>")


def cols(*items):
    """글 칸 여러 개를 옆으로 나란히(휴대폰에서는 위아래)"""
    return f'<div class="cols" style="--n:{len(items)}">' + "".join(f"<div>{i}</div>" for i in items) + "</div>"


def scr(id, name, *parts, cols=None, cls="", label=None):
    if "stack" in cls:   # 도식을 위에 크게, 글은 아래: 도식이 든 칸을 앞으로 보내고 제목을 그 칸에 붙인다
        head = next(h for h, _ in parts if h)
        parts = sorted(parts, key=lambda p: 'class="dgw' not in p[1])
        parts = [(head if k == 0 else "", c) for k, (_, c) in enumerate(parts)]
        cols = None
    st = f' style="--cols:{cols}"' if cols else ""
    nohd = "" if any(p[0] for p in parts) else " nohd"
    body = "".join(f'<div class="part p{k + 1}">{h}{c}</div>' for k, (h, c) in enumerate(parts))
    return Scr(id, name, f'<section class="scr{" " + cls if cls else ""}{nohd}" id="{id}" data-name="{E(name)}" '
                         f'aria-label="{E(label or name)}"{st}>{body}</section>')


def kv(rows):
    return '<dl class="kv">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows) + "</dl>"


def ls(items, cls=""):
    return f'<ul class="ls{" " + cls if cls else ""}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def tb(head, rows, cls=""):
    return (f'<table class="tb{" " + cls if cls else ""}">' + '<thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")


def duo(mine_title, mine, other_title, other):
    return (f'<div class="duo"><div class="mine"><h3>{mine_title}</h3>{ls(mine, "s")}</div>'
            f'<div><h3>{other_title}</h3>{ls(other, "s")}</div></div>')


def a(href, text):
    ext = ' target="_blank" rel="noopener"' if href.startswith("http") or href.endswith((".pdf", ".mp4")) else ""
    return f'<a class="lk" href="{href}"{ext}>{text}</a>'


# ---- 그림 ----
def mk(name, src, w=None, crop=None, q=84):
    """원본에서 사이트용 jpg 를 만든다(이미 있으면 그대로). 돌려주는 값 (주소, 너비, 높이)"""
    out = IMG / f"{name}.jpg"
    if not out.exists():
        im = Image.open(src).convert("RGB")
        if crop:
            im = im.crop(crop)
        if w and im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(out, quality=q, optimize=True, progressive=True)
    with Image.open(out) as im:
        return f"@@/assets/v3/img/{name}.jpg", im.width, im.height


def old(rel):
    """저장소에 이미 있는 그림(assets/v2, assets/image)"""
    with Image.open(ROOT / rel) as im:
        return f"@@/{rel}", im.width, im.height


def _img(g, alt, lazy=True):
    src, w, h = g
    return f'<img src="{src}" width="{w}" height="{h}" alt="{E(alt)}"' + (' loading="lazy"' if lazy else "") + ' decoding="async">'


PHONE_BTNS = '<i class="l"></i><i class="l"></i><i class="l"></i><i class="r"></i>'   # 왼쪽 셋(무음, 소리 둘), 오른쪽 하나(전원). 포트폴리오 PDF 부품.py phone() 과 같은 꼴


def _fig(kind, g, alt, cap, cls, lazy):
    inner = _img(g, alt, lazy)
    if kind == "ph":     # 아이폰 틀: 짙은 금속 테 + 검은 베젤 + 옆 버튼 넷. 크기는 CSS 가 칸에 맞춰 정한다
        inner = f'<span class="phf">{inner}{PHONE_BTNS}</span>'
    elif kind == "win":  # 옅은 판 위에 캡처 그대로(PDF 의 .wp)
        inner = f'<span class="wf">{inner}</span>'
    return (f'<figure class="{kind} {cls}" style="--ar:{g[1] / g[2]:.4f}"><div class="fb">{inner}</div>'
            + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")


def win(g, alt, cap=None, cls="fit", lazy=True):
    return _fig("win", g, alt, cap, cls, lazy)


def ph(g, alt, cap=None, cls="fit", lazy=True):
    return _fig("ph", g, alt, cap, cls, lazy)


def cert(g, alt, cap=None, cls="fit", lazy=True):
    return _fig("cert", g, alt, cap, cls, lazy)


def row(*items):
    return '<div class="row">' + "".join(items) + "</div>"


def video(src, poster, label, cap=None, cls="fit"):
    return (f'<figure class="win {cls}" style="--ar:{poster[1] / poster[2]:.4f}"><div class="fb"><span class="wf"><video controls preload="none" playsinline '
            f'poster="{poster[0]}" aria-label="{E(label)}"><source src="{src}" type="video/mp4"></video></span></div>'
            + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")


# ---- 도식 ----
KEYS = {"ai": "AI가 하는 단계", "f": "서버나 사람이 정하는 단계", "bad": "실패한 길", "n": "그 밖의 단계", "ext": "바깥 서비스"}


def dg(d, name, key=("ai", "f"), cap=None, cls="fit"):
    DGS.append((name, d))
    k = ""
    if key:
        key = [(c, KEYS[c]) if isinstance(c, str) else c for c in key]
        k = '<p class="key" aria-hidden="true">' + "".join(f'<span><i class="{c}"></i>{t}</span>' for c, t in key) + "</p>"
    return f'<figure class="dgw {cls}"><div class="fb">{d.both()}</div>{k}' + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>"


# ---- 전후 막대 ----
def meter(rows, legend=("고치기 전", "고친 뒤")):
    o = f'<div class="mt go-bars"><p class="lg"><span><i></i>{legend[0]}</span><span><i class="a"></i>{legend[1]}</span></p>'
    for k, (t, small, (bw, bt), (aw, at)) in enumerate(rows):
        o += (f'<div class="m" style="--k:{k}"><h4>{t}<small>{small}</small></h4>'
              f'<p class="bar b{" in" if bw >= 55 else ""}" style="--w:{bw}%"><span>{bt}</span></p>'
              f'<p class="bar a{" in" if aw >= 55 else ""}" style="--w:{aw}%"><span>{at}</span></p></div>')
    return o + "</div>"


# ---- 고르기 ----
def sw(items, cls="", lab="고르기"):
    """items: (단추 글, 칸 html, 단추 class). 단추를 누르면 그 칸만 보인다. JS 가 없으면 다 보인다."""
    bs = "".join(f'<button type="button" data-sw-b class="{c}" aria-pressed="false">{b}</button>' for b, _, c in items)

    def panel(p):
        if p.startswith("<figure"):
            return p.replace("<figure", "<figure data-sw-p", 1)
        if p.startswith('<div class="swp'):
            return p.replace('<div class="swp', '<div data-sw-p class="swp', 1)
        return f'<div data-sw-p class="swp">{p}</div>'
    return f'<div class="swbox {cls}" data-sw><div class="swb" role="group" aria-label="{lab}">{bs}</div>{"".join(panel(p) for _, p, _ in items)}</div>'


def tabs(items, lab="고르기", cls=""):
    """두 장을 한 장으로 합칠 때 쓴다. items: (단추 글, 칸 html[, 단추 class]). 칸에는 그림과 글을 섞어 넣고(세로로 쌓임), 단추를 누르면 그 칸만 보인다."""
    return sw([(it[0], f'<div class="swp multi">{it[1]}</div>', it[2] if len(it) > 2 else "") for it in items], cls=cls, lab=lab)


def eq(rows, note=None):
    """계산식을 글자로 크게: rows = (식, 값, 설명)"""
    return ('<div class="eq">' + "".join(f'<p><span>{a}</span><b>{b}</b>' + (f"<small>{c}</small>" if c else "") + "</p>" for a, b, c in rows)
            + (f'<p class="sm">{note}</p>' if note else "") + "</div>")


def gal(items, lab="화면 고르기"):
    """items: (단추 글, 'win'|'ph'|'video', 그림, alt, 설명[, 휴대폰 그림]).
    video 는 그림 자리에 (영상 주소, 포스터 그림). 휴대폰 그림을 주면 휴대폰(390)에서는 창 캡처 대신 그 그림을 아이폰 틀로 보인다.
    설명은 창 캡처 쪽 figcaption 한 곳에만 둔다(휴대폰 틀 쪽에 또 두면 글이 두 번 들어감). 휴대폰(390)에서는 CSS 가 창 캡처의 그림 칸만 숨겨 설명을 휴대폰 그림 아래에 보인다."""
    out = []
    for it in items:
        b, kind, g, alt, note = it[:5]
        if kind == "html":       # 그림 자리에 html(휴대폰 셋 줄, 도식과 글)을 그대로. alt 는 쓰지 않음
            f = f'<div class="swp multi">{g}' + (f'<p class="sm">{note}</p>' if note else "") + "</div>"
        elif kind == "video":
            f = video(g[0], g[1], alt, note, cls="fit swp")
        else:
            f = (win if kind == "win" else ph)(g, alt, note, cls="fit swp")
        if len(it) > 5 and it[5]:
            f = '<div class="swp alt2">' + f.replace(' swp"', '"', 1) + ph(it[5], alt, None, cls="fit").replace('<figure class="ph fit"', '<figure class="ph fit alt-ph"', 1) + "</div>"
        out.append((b, f, ""))
    return sw(out, lab=lab)


def guide(rows, groups=((0, "고치기 전 기록"), (2, "기준대로 찾기"), (7, "고치기"), (8, "다시 측정, 기록"))):
    """점검 가이드 열 단계 표. rows: (이름, 한 일, 기준과 도구)"""
    g = dict(groups)
    return '<ol class="gd" start="0">' + "".join(
        f'<li{" class=g" if i in g else ""}><u>{i}</u><b>{t}</b><p>{did}<em>{tool}</em></p></li>' for i, (t, did, tool) in enumerate(rows)) + "</ol>"
