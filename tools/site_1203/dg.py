"""도식 SVG 만들기: 칸(열, 행)에 상자를 놓고 화살표로 잇는다. 같은 자료에서 가로판과 세로판을 낸다.

규칙(svg-diagram 스킬): 상자 사이 25~30, 화살표는 상자에서 5 떨어져 시작해 11 앞에서 끝나고 머리가 6 나감,
꺾이는 선은 곡선, 글자는 상자 가운데(baseline = 가운데 + 글자 크기 x 0.35), 한글 글꼴 목록 선언.
색은 사이트 규칙: 먹색 선, AI 단계는 프로젝트 색 테두리, 사람이나 서버가 정하는 단계는 프로젝트 색 면, 실패한 길은 점선.
"""
from html import escape

FONT = "'Pretendard Variable',Pretendard,'Apple SD Gothic Neo','Malgun Gothic','Noto Sans CJK KR',system-ui,sans-serif"
INK, SUB, RULE, TRAY = "#1d1d1f", "#55555c", "#c9c9d1", "#f2f2f4"


def tw(s, fs):
    """글자 너비 어림: 한글 1em, 영문 대문자와 숫자 0.64em, 그 밖 0.54em"""
    w = 0.0
    for ch in s:
        if ord(ch) >= 0x1100:
            w += 1.0
        elif ch == " ":
            w += 0.28
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * fs


def wrap(s, fs, maxw):
    out = []
    for seg in str(s).split("\n"):
        cur = ""
        for word in seg.split(" "):
            t = (cur + " " + word).strip()
            if cur and tw(t, fs) > maxw:
                out.append(cur)
                cur = word
            else:
                cur = t
        out.append(cur)
    return out


class D:
    def __init__(s, cw=176, vcw=None, gx=28, gy=28, fs=15, sfs=13, pad=11, alt=""):
        s.cw, s.vcw, s.gx, s.gy, s.fs, s.sfs, s.pad, s.alt = cw, vcw, gx, gy, fs, sfs, pad, alt
        s.items = []      # 그리는 차례(움직임 차례)
        s.boxes = {}
        s.groups, s.lanes, s.notes = [], {}, []

    def box(s, id, c, r, label, sub=None, kind="n", cs=1, v=None, vcs=None):
        b = dict(t="box", id=id, c=c, r=r, label=label, sub=sub, kind=kind, cs=cs, v=v, vcs=vcs)
        s.boxes[id] = b
        s.items.append(b)
        return s

    def edge(s, a, b, label=None, kind="solid", via=None, vvia=None, both=False):
        s.items.append(dict(t="edge", a=a, b=b, label=label, kind=kind, via=via, vvia=vvia, both=both))
        return s

    def group(s, label, ids, id=None):
        """id 를 주면 화살표를 묶음 테두리에 댈 수 있다: edge("g1", "db")"""
        s.groups.append((label, ids, id))
        return s

    def lane(s, r, label):
        s.lanes[r] = label
        return s

    # ---- 배치 ----
    def _layout(s, vert):
        cw = (s.vcw or s.cw) if vert else s.cw
        gx, gy = s.gx, s.gy
        if vert:   # 세로판: 옆 간격은 좁게, 묶음이 있으면 위아래 간격을 넓혀 화살표가 보이게
            gx, gy = min(s.gx, 26), (max(s.gy, 44) if s.groups else s.gy)
        fs = s.fs if not vert else min(s.fs, 14)
        sfs = s.sfs if not vert else min(s.sfs, 13)
        lh, slh = fs * 1.38, sfs * 1.4
        P = {}
        for b in s.boxes.values():
            if vert:
                c, r = b["v"] if b["v"] else (b["r"], b["c"])
                cs = b["vcs"] or 1
            else:
                c, r, cs = b["c"], b["r"], b["cs"]
            w = cs * cw + (cs - 1) * gx
            L = wrap(b["label"], fs, w - 2 * s.pad)
            S = wrap(b["sub"], sfs, w - 2 * s.pad) if b["sub"] else []
            h = 2 * s.pad + len(L) * lh + (len(S) * slh + 3 if S else 0)
            P[b["id"]] = dict(c=c, r=r, cs=cs, w=w, L=L, S=S, h=max(h, fs * 3))
        rows = sorted({p["r"] for p in P.values()})
        gtop = {}   # 묶음 제목 자리
        for label, ids, _ in s.groups:
            r0 = min(P[i]["r"] for i in ids)
            gtop[r0] = 22
        lane_w = 0
        lane_h = 0
        if s.lanes:
            if vert:
                lane_h = 26
            else:
                lane_w = max(tw(t, 14) for t in s.lanes.values()) + 18
        y = 14 + lane_h
        ry, rh = {}, {}
        for r in rows:
            y += gtop.get(r, 0)
            ry[r] = y
            rh[r] = max(p["h"] for p in P.values() if p["r"] == r)
            y += rh[r] + gy
        H = y - gy + 14
        x0 = 14 + lane_w
        for p in P.values():
            p["x"] = x0 + p["c"] * (cw + gx)
            p["y"] = ry[p["r"]]
            p["h"] = rh[p["r"]]
        W = max(p["x"] + p["w"] for p in P.values()) + 14
        G = {}
        for label, ids, gid in s.groups:
            x1, y1 = min(P[i]["x"] for i in ids) - 12, min(P[i]["y"] for i in ids) - 26
            x2 = max(P[i]["x"] + P[i]["w"] for i in ids) + 12
            y2 = max(P[i]["y"] + P[i]["h"] for i in ids) + 12
            G[gid or label] = dict(x=x1, y=y1, w=x2 - x1, h=y2 - y1, r=None, c=None, label=label)
            W = max(W, x2 + 14)
            H = max(H, y2 + 14)
        s._G = G
        return P, W, H, fs, sfs, lh, slh, ry, rh, cw, x0

    def _via(s, e, P, vert):
        Q = {**P, **s._G}
        a, b = Q[e["a"]], Q[e["b"]]
        via = (e["vvia"] if vert else e["via"])
        if not via and vert and e["via"]:
            via = "v" if e["via"] == "h" else "h"
        if not via:   # 옆으로 떨어져 있으면 옆으로, 아니면 위아래로
            via = "h" if (b["x"] >= a["x"] + a["w"] or a["x"] >= b["x"] + b["w"]) else "v"
        if via == "h":
            d = 1 if b["x"] + b["w"] / 2 > a["x"] + a["w"] / 2 else -1
        else:
            d = 1 if b["y"] + b["h"] / 2 > a["y"] + a["h"] / 2 else -1
        return via, d

    def _slots(s, P, vert):
        """같은 상자의 같은 변에 닿는 선이 여럿이면 닿는 자리를 나눠 선이 겹치거나 엇갈리지 않게 한다.
        돌려주는 값: {선 번호: (들어오는 자리, 들어오는 수, 나가는 자리, 나가는 수)}"""
        Q = {**P, **s._G}
        ins, outs = {}, {}
        for i, it in enumerate(s.items):
            if it["t"] != "edge":
                continue
            via, d = s._via(it, P, vert)
            a, b = Q[it["a"]], Q[it["b"]]
            if via == "h":
                ins.setdefault((it["b"], via, d), []).append((a["y"], a["x"], i))
                outs.setdefault((it["a"], via, d), []).append((b["y"], b["x"], i))
            else:
                ins.setdefault((it["b"], via, d), []).append((a["x"], a["y"], i))
                outs.setdefault((it["a"], via, d), []).append((b["x"], b["y"], i))
        R = {}
        for grp, lst in ins.items():
            for k, (_, _, i) in enumerate(sorted(lst)):
                R.setdefault(i, [0, 1, 0, 1])[0:2] = [k, len(lst)]
        for grp, lst in outs.items():
            for k, (_, _, i) in enumerate(sorted(lst)):
                R.setdefault(i, [0, 1, 0, 1])[2:4] = [k, len(lst)]
        return R

    def _edge(s, e, P, vert, slot=(0, 1, 0, 1)):
        Q = {**P, **s._G}
        a, b = Q[e["a"]], Q[e["b"]]
        ax, ay, bx, by = a["x"] + a["w"] / 2, a["y"] + a["h"] / 2, b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
        via, d = s._via(e, P, vert)
        ki, ni, ko, no = slot
        s0 = 11 if e["both"] else 5
        if via == "h":
            sx, ex = (a["x"] + a["w"] + s0, b["x"] - 11) if d > 0 else (a["x"] - s0, b["x"] + b["w"] + 11)
            sy, ey = ay, by
            if ni > 1:
                ey = b["y"] + b["h"] * (ki + 1) / (ni + 1)
            if no > 1:
                sy = a["y"] + a["h"] * (ko + 1) / (no + 1)
            if ni == 1 and no == 1 and a["y"] + 8 <= by <= a["y"] + a["h"] - 8:
                sy = by
            elif ni == 1 and no == 1 and b["y"] + 8 <= ay <= b["y"] + b["h"] - 8:
                ey = ay
            rot = 0 if d > 0 else 180
            if abs(sy - ey) < 1:
                path = f"M{sx:.1f},{sy:.1f} L{ex:.1f},{ey:.1f}"
                lx, ly, anc = (sx + ex) / 2, sy - 8, "middle"
            else:
                mx = (sx + ex) / 2
                path = f"M{sx:.1f},{sy:.1f} C{mx:.1f},{sy:.1f} {mx:.1f},{ey:.1f} {ex:.1f},{ey:.1f}"
                lx, ly, anc = ex - 2 * d, ey - 9, ("end" if d > 0 else "start")
        else:
            sy, ey = (a["y"] + a["h"] + s0, b["y"] - 11) if d > 0 else (a["y"] - s0, b["y"] + b["h"] + 11)
            sx, ex = ax, bx
            if ni > 1:
                ex = b["x"] + b["w"] * (ki + 1) / (ni + 1)
            if no > 1:
                sx = a["x"] + a["w"] * (ko + 1) / (no + 1)
            if ni == 1 and no == 1 and a["x"] + 8 <= bx <= a["x"] + a["w"] - 8:
                sx = bx
            elif ni == 1 and no == 1 and b["x"] + 8 <= ax <= b["x"] + b["w"] - 8:
                ex = ax
            rot = 90 if d > 0 else 270
            if abs(sx - ex) < 1:
                path = f"M{sx:.1f},{sy:.1f} L{ex:.1f},{ey:.1f}"
                lx, ly, anc = sx + 9, (sy + ey) / 2 + 4, "start"
            else:
                my = (sy + ey) / 2
                path = f"M{sx:.1f},{sy:.1f} C{sx:.1f},{my:.1f} {ex:.1f},{my:.1f} {ex:.1f},{ey:.1f}"
                lx, ly, anc = ex + 9, ey - 4 * d, "start"
        heads = [(ex, ey, rot)]
        if e["both"]:
            heads.append((sx, sy, (rot + 180) % 360))
        return path, heads, (lx, ly, anc)

    def render(s, vert=False, standalone=None):
        """standalone: {'c': 프로젝트 색, 'cs': 선 색, 'on': 색 면 위 글자 색} 을 주면 색을 직접 써서 파일로 쓸 수 있는 SVG"""
        P, W, H, fs, sfs, lh, slh, ry, rh, cw, x0 = s._layout(vert)
        o = []
        cls = "dg dg-v" if vert else "dg dg-h"
        o.append(f'<svg class="{cls}" viewBox="0 0 {W:.0f} {H:.0f}" style="--w:{W / 10:.1f}rem;--r:{W / H:.4f}" '
                 f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(s.alt)}">')
        if standalone:
            c, cs_, on = standalone["c"], standalone["cs"], standalone["on"]
            o[0] = o[0].replace(f'class="{cls}" ', "").replace(f' style="--w:{W / 10:.1f}rem;--r:{W / H:.4f}"', f' width="{W:.0f}"')
            o.append(f"<style>text{{font-family:{FONT};fill:{INK}}}.bx{{fill:#fff;stroke:{INK};stroke-width:1.5}}"
                     f".b-ai .bx{{stroke:{cs_};stroke-width:2.5}}.b-f .bx{{fill:{c};stroke:{c}}}.b-f text{{fill:{on}}}"
                     f".b-bad .bx{{fill:{TRAY};stroke-dasharray:5 4}}.b-ext .bx{{fill:{TRAY};stroke:{RULE}}}"
                     f".sb{{fill:{SUB}}}.b-f .sb{{fill:{on};opacity:.86}}.ln{{fill:none;stroke:{INK};stroke-width:1.5}}"
                     f".ln.d{{stroke-dasharray:5 4}}.ah{{fill:{INK}}}.gp{{fill:none;stroke:{RULE};stroke-dasharray:6 4}}"
                     f".gt,.lt{{fill:{SUB}}}.el{{fill:{SUB};stroke:#fff;stroke-width:4;paint-order:stroke}}</style>")
        # 1 바탕: 묶음, 줄 이름
        for g in s._G.values():
            o.append(f'<rect class="gp" x="{g["x"]:.1f}" y="{g["y"]:.1f}" width="{g["w"]:.1f}" height="{g["h"]:.1f}" rx="10"/>'
                     f'<text class="gt" x="{g["x"] + 10:.1f}" y="{g["y"] + 16:.1f}" font-size="13">{escape(g["label"])}</text>')
        for r, t in s.lanes.items():
            if vert:
                x = x0 + r * (cw + min(s.gx, 26)) + cw / 2
                o.append(f'<text class="lt" x="{x:.1f}" y="28" font-size="14" font-weight="800" text-anchor="middle">{escape(t)}</text>')
            elif r in ry:
                o.append(f'<text class="lt" x="14" y="{ry[r] + rh[r] / 2 + 5:.1f}" font-size="14" font-weight="800">{escape(t)}</text>')
        # 2 선, 3 상자 (움직임 차례는 정의한 차례)
        eo, bo = [], []
        slots = s._slots(P, vert)
        for i, it in enumerate(s.items):
            if it["t"] == "edge":
                path, heads, (lx, ly, anc) = s._edge(it, P, vert, slots.get(i, (0, 1, 0, 1)))
                d = " d" if it["kind"] == "dash" else ""
                pl = "" if d else ' pathLength="1"'
                g = f'<g class="e" style="--i:{i}"><path class="ln{d}" d="{path}"{pl}/>'
                for hx, hy, rot in heads:
                    g += f'<path class="ah" d="M-2,-4 L6,0 L-2,4 L0,0 z" transform="translate({hx:.1f},{hy:.1f}) rotate({rot})"/>'
                if it["label"]:
                    g += f'<text class="el" x="{lx:.1f}" y="{ly:.1f}" font-size="13" text-anchor="{anc}">{escape(it["label"])}</text>'
                eo.append(g + "</g>")
            else:
                p = P[it["id"]]
                cx = p["x"] + p["w"] / 2
                th = len(p["L"]) * lh + (len(p["S"]) * slh + 3 if p["S"] else 0)
                ty = p["y"] + (p["h"] - th) / 2 + lh / 2 + fs * 0.35
                g = (f'<g class="b b-{it["kind"]}" style="--i:{i}"><rect class="bx" x="{p["x"]:.1f}" y="{p["y"]:.1f}" '
                     f'width="{p["w"]:.1f}" height="{p["h"]:.1f}" rx="7"/>')
                for k, line in enumerate(p["L"]):
                    g += f'<text x="{cx:.1f}" y="{ty + k * lh:.1f}" font-size="{fs}" font-weight="700" text-anchor="middle">{escape(line)}</text>'
                sy = ty + (len(p["L"]) - 1) * lh + lh / 2 + 3 + slh / 2 + (sfs - fs) * 0.35
                for k, line in enumerate(p["S"]):
                    g += f'<text class="sb" x="{cx:.1f}" y="{sy + k * slh:.1f}" font-size="{sfs}" text-anchor="middle">{escape(line)}</text>'
                if it["kind"] == "bad":   # 색에만 기대지 않게 가위표
                    x, y = p["x"] + p["w"] - 13, p["y"] + 13
                    g += f'<path class="ln" d="M{x - 4},{y - 4} L{x + 4},{y + 4} M{x + 4},{y - 4} L{x - 4},{y + 4}"/>'
                bo.append(g + "</g>")
        o += eo + bo
        o.append("</svg>")
        return "".join(o)

    def both(s):
        return s.render(False) + s.render(True)


class Seq:
    """차례 도식: 위에 참여자를 나란히 놓고, 아래로 시간 차례대로 주고받는 것을 화살표로 그린다.
    actors: (id, 이름, 설명, kind). msg(보내는 쪽, 받는 쪽, 글, kind=solid|dash). note(누구, 글, 설명, kind): 그 참여자가 혼자 하는 일."""

    def __init__(s, actors, cw=150, vcw=86, gap=44, vgap=12, fs=14, lfs=13, alt=""):
        s.actors, s.cw, s.vcw, s.gap, s.vgap, s.fs, s.lfs, s.alt = actors, cw, vcw, gap, vgap, fs, lfs, alt
        s.rows = []

    def msg(s, a, b, label, kind="solid"):
        s.rows.append(dict(t="msg", a=a, b=b, label=label, kind=kind))
        return s

    def note(s, a, label, sub=None, kind="f", to=None):
        s.rows.append(dict(t="note", a=a, to=to, label=label, sub=sub, kind=kind))
        return s

    def render(s, vert=False, standalone=None):
        cw, gap = (s.vcw, s.vgap) if vert else (s.cw, s.gap)
        fs, lfs = (min(s.fs, 13), min(s.lfs, 13)) if vert else (s.fs, s.lfs)
        lh, llh, pad = fs * 1.38, lfs * 1.4, 9
        X = {a[0]: 14 + cw / 2 + i * (cw + gap) for i, a in enumerate(s.actors)}
        W = 14 * 2 + len(s.actors) * cw + (len(s.actors) - 1) * gap
        heads = [(a, wrap(a[1], fs, cw - 2 * pad), wrap(a[2], lfs, cw - 2 * pad) if a[2] else []) for a in s.actors]
        hh = max(2 * pad + len(L) * lh + (len(S) * llh + 2 if S else 0) for _, L, S in heads)
        y, eo, bo = 14 + hh + 22, [], []
        for i, r in enumerate(s.rows, start=len(s.actors)):
            if r["t"] == "msg":
                xa, xb = X[r["a"]], X[r["b"]]
                d = 1 if xb > xa else -1
                L = wrap(r["label"], lfs, abs(xb - xa) - 18)
                g = f'<g class="e" style="--i:{i}">'
                for k, line in enumerate(L):
                    g += f'<text class="ml" x="{(xa + xb) / 2:.1f}" y="{y + k * llh + lfs * .8:.1f}" font-size="{lfs}" text-anchor="middle">{escape(line)}</text>'
                ly = y + len(L) * llh + 5
                dash = " d" if r["kind"] == "dash" else ""
                g += (f'<path class="ln{dash}" d="M{xa + 5 * d:.1f},{ly:.1f} L{xb - 9 * d:.1f},{ly:.1f}"' + ("" if dash else ' pathLength="1"') + "/>"
                      f'<path class="ah" d="M-2,-4 L6,0 L-2,4 L0,0 z" transform="translate({xb - 9 * d:.1f},{ly:.1f}) rotate({0 if d > 0 else 180})"/></g>')
                eo.append(g)
                y = ly + 20
            else:
                x1 = X[r["a"]] - cw / 2
                x2 = (X[r["to"]] if r["to"] else X[r["a"]]) + cw / 2
                w = x2 - x1
                L = wrap(r["label"], lfs, w - 2 * pad)
                S = wrap(r["sub"], lfs - 1, w - 2 * pad) if r["sub"] else []
                h = 2 * pad + len(L) * llh + len(S) * (llh - 1)
                g = f'<g class="b b-{r["kind"]}" style="--i:{i}"><rect class="bx" x="{x1:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6"/>'
                ty = y + pad + lfs * .85
                for k, line in enumerate(L):
                    g += f'<text x="{x1 + w / 2:.1f}" y="{ty + k * llh:.1f}" font-size="{lfs}" font-weight="700" text-anchor="middle">{escape(line)}</text>'
                for k, line in enumerate(S):
                    g += f'<text class="sb" x="{x1 + w / 2:.1f}" y="{ty + len(L) * llh + k * (llh - 1):.1f}" font-size="{lfs - 1}" text-anchor="middle">{escape(line)}</text>'
                if r["kind"] == "bad":
                    cx, cy = x2 - 12, y + 12
                    g += f'<path class="ln" d="M{cx - 4},{cy - 4} L{cx + 4},{cy + 4} M{cx + 4},{cy - 4} L{cx - 4},{cy + 4}"/>'
                bo.append(g + "</g>")
                y += h + 16
        H = y + 6
        cls = "dg dg-v" if vert else "dg dg-h"
        o = [f'<svg class="{cls}" viewBox="0 0 {W:.0f} {H:.0f}" style="--w:{W / 10:.1f}rem;--r:{W / H:.4f}" '
             f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(s.alt)}">']
        if standalone:
            c, cs_, on = standalone["c"], standalone["cs"], standalone["on"]
            o[0] = o[0].replace(f'class="{cls}" ', "").replace(f' style="--w:{W / 10:.1f}rem;--r:{W / H:.4f}"', f' width="{W:.0f}"')
            o.append(f"<style>text{{font-family:{FONT};fill:{INK}}}.bx{{fill:#fff;stroke:{INK};stroke-width:1.5}}"
                     f".b-ai .bx{{stroke:{cs_};stroke-width:2.5}}.b-f .bx{{fill:{c};stroke:{c}}}.b-f text{{fill:{on}}}"
                     f".b-bad .bx{{fill:{TRAY};stroke-dasharray:5 4}}.b-ext .bx{{fill:{TRAY};stroke:{RULE}}}"
                     f".sb{{fill:{SUB}}}.b-f .sb{{fill:{on};opacity:.86}}.ln{{fill:none;stroke:{INK};stroke-width:1.5}}"
                     f".ln.d{{stroke-dasharray:5 4}}.ah{{fill:{INK}}}.gp{{fill:none;stroke:{RULE};stroke-dasharray:6 4}}"
                     f".ml{{fill:{INK};stroke:#fff;stroke-width:4;paint-order:stroke}}</style>")
        for a in s.actors:   # 1 바탕: 세로 줄
            o.append(f'<path class="gp" d="M{X[a[0]]:.1f},{14 + hh:.1f} L{X[a[0]]:.1f},{H - 8:.1f}"/>')
        o += eo
        for i, (a, L, S) in enumerate(heads):
            x = X[a[0]] - cw / 2
            th = len(L) * lh + (len(S) * llh + 2 if S else 0)
            ty = 14 + (hh - th) / 2 + lh / 2 + fs * .35
            g = f'<g class="b b-{a[3]}" style="--i:{i}"><rect class="bx" x="{x:.1f}" y="14" width="{cw}" height="{hh:.1f}" rx="7"/>'
            for k, line in enumerate(L):
                g += f'<text x="{X[a[0]]:.1f}" y="{ty + k * lh:.1f}" font-size="{fs}" font-weight="700" text-anchor="middle">{escape(line)}</text>'
            for k, line in enumerate(S):
                g += f'<text class="sb" x="{X[a[0]]:.1f}" y="{ty + len(L) * lh + 2 + k * llh - (fs - lfs) * .35:.1f}" font-size="{lfs}" text-anchor="middle">{escape(line)}</text>'
            o.append(g + "</g>")
        o += bo
        o.append("</svg>")
        return "".join(o)

    def both(s):
        return s.render(False) + s.render(True)


def flow(nodes, alt="", cw=168, vcw=250, per_row=None, vper=1, **kw):
    """한 줄 흐름. nodes: (label, sub, kind) 또는 label. 세로판은 한 줄로 내려감."""
    d = D(cw=cw, vcw=vcw, alt=alt, **kw)
    prev = None
    for i, n in enumerate(nodes):
        if isinstance(n, str):
            n = (n, None, "n")
        label, sub, kind = (list(n) + [None, "n"])[:3] if len(n) < 3 else n
        c, r = (i, 0) if not per_row else (i % per_row, i // per_row)
        if per_row and r % 2:   # 둘째 줄은 거꾸로 놓아 화살표가 상자를 가로지르지 않게
            c = per_row - 1 - c
        vc, vr = i % vper, i // vper   # 세로판: vper 칸씩, 둘째 줄부터 번갈아 거꾸로
        d.box(f"n{i}", c, r, label, sub, kind or "n", v=(vper - 1 - vc if vr % 2 else vc, vr))
        if prev is not None:
            d.edge(prev, f"n{i}")
        prev = f"n{i}"
    return d


def _head(cls, W, H, alt, st, extra=""):
    """svg 여는 태그. st(standalone)가 있으면 색을 직접 쓴 style 을 같이 낸다"""
    if not st:
        return [f'<svg class="{cls}" viewBox="0 0 {W:.0f} {H:.0f}" style="--w:{W / 10:.1f}rem;--r:{W / H:.4f}" '
                f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(alt)}">']
    return [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(alt)}">',
            f"<style>text{{font-family:{FONT};fill:{INK}}}.sb{{fill:{SUB}}}.tk{{fill:none;stroke:{st['c']};stroke-width:6;stroke-linecap:round}}"
            f".dot{{fill:#fff;stroke:{st['c']};stroke-width:4}}.t-f .dot{{fill:{st['cs']};stroke:{st['cs']}}}.ax{{stroke:{INK};stroke-width:1.5}}"
            f".br{{fill:#dcdce2}}.t-f .br{{fill:{st['c']}}}{extra}</style>"]


class Line:
    """시간줄: 사이트 메인의 노선도와 같은 꼴. 굵은 줄 위에 역(날짜)을 놓고 아래에 한 일을 적는다.
    items: (날짜, 글, 설명, kind) kind f 는 색을 채운 역(방향을 정한 날)"""

    def __init__(s, items, cw=150, fs=14, alt=""):
        s.items, s.cw, s.fs, s.alt = [(list(i) + [None, "n"])[:4] for i in items], cw, fs, alt

    def render(s, vert=False, standalone=None):
        fs, sfs = s.fs, s.fs - 1.5
        lh, slh = fs * 1.36, sfs * 1.4
        cls = "dg dg-v" if vert else "dg dg-h"
        o, n = [], len(s.items)
        if not vert:
            cw = s.cw
            W = 28 + n * cw
            rows = [(wrap(t, fs, cw - 18), wrap(u, sfs, cw - 18) if u else []) for _, t, u, _ in s.items]
            H = 62 + max(len(L) * lh + len(S) * slh for L, S in rows) + 14
            x = lambda i: 14 + cw / 2 + i * cw  # noqa: E731
            o.append(f'<g class="e" style="--i:0"><path class="tk" pathLength="1" d="M{x(0):.1f},42 L{x(n - 1):.1f},42"/></g>')
            for i, ((d, _, _, k), (L, S)) in enumerate(zip(s.items, rows)):
                g = (f'<g class="b t-{k}" style="--i:{i + 1}"><text x="{x(i):.1f}" y="22" font-size="{fs + 1}" font-weight="800" text-anchor="middle">{escape(d)}</text>'
                     f'<circle class="dot" cx="{x(i):.1f}" cy="42" r="8"/>')
                y = 62 + fs
                for line in L:
                    g += f'<text x="{x(i):.1f}" y="{y:.1f}" font-size="{fs}" font-weight="700" text-anchor="middle">{escape(line)}</text>'
                    y += lh
                for line in S:
                    g += f'<text class="sb" x="{x(i):.1f}" y="{y - (fs - sfs):.1f}" font-size="{sfs}" text-anchor="middle">{escape(line)}</text>'
                    y += slh
                o.append(g + "</g>")
        else:
            W, tx, lx = 330, 96, 78
            rows = [(wrap(t, fs, W - tx - 14), wrap(u, sfs, W - tx - 14) if u else []) for _, t, u, _ in s.items]
            ys, y = [], 24
            for L, S in rows:
                ys.append(y)
                y += max(len(L) * lh + len(S) * slh, 30) + 16
            H = y
            o.append(f'<g class="e" style="--i:0"><path class="tk" pathLength="1" d="M{lx},{ys[0]} L{lx},{ys[-1]}"/></g>')
            for i, ((d, _, _, k), (L, S)) in enumerate(zip(s.items, rows)):
                g = (f'<g class="b t-{k}" style="--i:{i + 1}"><text x="{lx - 16}" y="{ys[i] + fs * .35:.1f}" font-size="{fs}" font-weight="800" text-anchor="end">{escape(d)}</text>'
                     f'<circle class="dot" cx="{lx}" cy="{ys[i]}" r="8"/>')
                y = ys[i] + fs * .35
                for line in L:
                    g += f'<text x="{tx}" y="{y:.1f}" font-size="{fs}" font-weight="700">{escape(line)}</text>'
                    y += lh
                for line in S:
                    g += f'<text class="sb" x="{tx}" y="{y - (fs - sfs):.1f}" font-size="{sfs}">{escape(line)}</text>'
                    y += slh
                o.append(g + "</g>")
        return "".join(_head(cls, W, H, s.alt, standalone) + o + ["</svg>"])

    def both(s):
        return s.render(False) + s.render(True)


class Bars:
    """세로 막대: 값이 차례로 달라진 것(점수). items: (막대 위 글, 값 0~100, 아래 글, 설명, kind)"""

    def __init__(s, items, bw=118, gap=44, top=160, fs=14, alt=""):
        s.items, s.bw, s.gap, s.top, s.fs, s.alt = items, bw, gap, top, fs, alt

    def render(s, vert=False, standalone=None):
        bw, gap = (70, 12) if vert else (s.bw, s.gap)
        fs, sfs = s.fs, s.fs - 1.5
        lh, slh = fs * 1.36, sfs * 1.4
        cw = bw + gap
        n = len(s.items)
        W = 28 + n * cw - gap + (gap if not vert else 0)
        base = 34 + s.top
        rows = [(wrap(t, fs, cw - 10), wrap(u, sfs, cw - 10) if u else []) for _, _, t, u, _ in s.items]
        H = base + 12 + max(len(L) * lh + len(S) * slh for L, S in rows) + 14
        x0 = 14 + (gap / 2 if not vert else 0)
        o = [f'<path class="ax" d="M14,{base} L{W - 14},{base}"/>']
        for i, ((lab, v, _, _, k), (L, S)) in enumerate(zip(s.items, rows)):
            x, h = x0 + i * cw, max(s.top * v / 100, 3)
            cx = x + bw / 2
            g = (f'<g class="b t-{k}" style="--i:{i}"><rect class="br" x="{x:.1f}" y="{base - h:.1f}" width="{bw}" height="{h:.1f}" rx="4"/>'
                 f'<text x="{cx:.1f}" y="{base - h - 9:.1f}" font-size="{fs + 3}" font-weight="800" text-anchor="middle">{escape(lab)}</text>')
            y = base + 12 + fs
            for line in L:
                g += f'<text x="{cx:.1f}" y="{y:.1f}" font-size="{fs}" font-weight="700" text-anchor="middle">{escape(line)}</text>'
                y += lh
            for line in S:
                g += f'<text class="sb" x="{cx:.1f}" y="{y - (fs - sfs):.1f}" font-size="{sfs}" text-anchor="middle">{escape(line)}</text>'
                y += slh
            o.append(g + "</g>")
        cls = "dg dg-v" if vert else "dg dg-h"
        return "".join(_head(cls, W, H, s.alt, standalone) + o + ["</svg>"])

    def both(s):
        return s.render(False) + s.render(True)


if __name__ == "__main__":   # 스스로 확인: 글자 감싸기와 화살표 띄움
    assert wrap("카카오 검색으로 장소 후보", 15, 100) == ["카카오", "검색으로 장소", "후보"]
    d = flow(["가", "나"], alt="t")
    P, *_ = d._layout(False)
    path, heads, _ = d._edge(d.items[2], P, False)
    sx = float(path.split(",")[0][1:])
    assert abs(sx - (P["n0"]["x"] + P["n0"]["w"] + 5)) < .1 and abs(heads[0][0] - (P["n1"]["x"] - 11)) < .1
    assert d.render().count("<rect") == 2 and "&amp;" in D(alt="a&b").box("x", 0, 0, "a").render()
    t = Line([("10.05", "시작"), ("11.29", "끝", None, "f")], alt="t")
    assert t.render().count("<circle") == 2 and "t-f" in t.render(True) and Bars([("D 30", 30, "처음", None, "n")]).render().count("<rect") == 1
    m = D(alt="t").box("a", 0, 0, "a").box("b", 0, 1, "b").box("c", 1, 0, "c").edge("a", "c").edge("b", "c")
    Pm, *_ = m._layout(False)
    sl = m._slots(Pm, False)
    e1 = m._edge(m.items[3], Pm, False, sl[3])[1][0][1]
    e2 = m._edge(m.items[4], Pm, False, sl[4])[1][0][1]
    assert e1 < e2 and abs(e1 - (Pm["c"]["y"] + Pm["c"]["h"] / 3)) < .1, (e1, e2)
    print("dg ok")
