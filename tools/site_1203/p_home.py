"""메인(index.html)과 경력과 수상(record.html). 글은 이력서, 포트폴리오 PDF 와 같은 문장(클로드C 최최최종_1204 끝_1204b.md 사이트용 문장 표).
메인은 소개와 연락처, 그리고 프로젝트 줄 목록이다. 줄을 누르면 그 프로젝트 쪽으로 들어간다(12-04 대표 답: 예전 사이트처럼 들어가는 구조)."""
from html import escape as E
from kit import scr, part, hd, kv, old, _img, cert as certfig, Scr

INK = "#1d1d1f"
CH = '<svg class="ch" viewBox="0 0 16 16" aria-hidden="true"><polyline points="6,3 11,8 6,13"/></svg>'   # 줄 끝의 들어감 표시(아래 막대의 다음 단추와 같은 꼴)


def _th(g, alt):
    src, w, h = g
    return f'<img class="th" src="{src}" width="{w}" height="{h}" alt="{E(alt)}" decoding="async">'


def home(projects):
    rows = ""
    for p in projects:
        rows += (f'<li style="--c:{p["c"]}"><a href="{p["file"]}"><i></i>{_th(p["thumb"], p["name"] + " 화면")}'
                 f'<span class="tx"><b>{p["name"]}</b><em>{p["got"]}</em><span>{p["one"]}, {p["role"]}, {len(p["screens"])}장</span></span>{CH}</a></li>')
    rows += (f'<li style="--c:{INK}"><a href="record.html"><i></i>{_th(old("assets/v2/cert-miraenaeil.jpg"), "미래내일 일경험 수료증")}'
             f'<span class="tx"><b>경력과 수상</b><em></em><span>경력, 교육, 활동, 교내외 수상 9건, 자격증 2건, 수료증, {len(RECORD["screens"])}장</span></span>{CH}</a></li>')
    who = (f'<div class="who">{_img(old("assets/v2/photo.jpg"), "정상연 증명사진", lazy=False).replace("<img", "<img class=\"photo\"")}'
           '<div class="id"><h1>정상연</h1>'
           '<p class="role">AI 에이전트 개발, 백엔드 개발</p></div>'
           '<div class="txt"><p class="lead">틀리면 안 되는 금액과 장소는 AI가 아니라 서버가 정하게 만드는 개발자입니다.</p>'
           '<p class="intro">임금체불 계산 서비스에서는 금액은 계산 엔진만 내놓게 했고, 여행 일정 서비스에서는 AI가 있지도 않은 장소를 지어내는 일이 있어 장소 후보를 카카오 검색 결과에서만 모으게 했습니다.</p>'
           '<p class="intro">전공 동아리 회장으로 스터디를 꾸렸고 전공 멘토로 후배의 쇼핑몰 개발을 도왔습니다. 최근에는 여러 AI에 일을 나눠 맡기며 개발하고 있습니다. 되돌리기 어려운 결정은 AI에 맡기지 않고 직접 판단합니다.</p>'
           '</div></div>')
    side = ('<div class="side">' + kv([
        ("메일", '<a href="mailto:j.sangyeon6@gmail.com">j.sangyeon6@gmail.com</a>'),
        ("전화", '<a href="tel:01042113521">010-4211-3521</a>'),
        ("GitHub", '<a href="https://github.com/ynkite" target="_blank" rel="noopener">github.com/ynkite</a>'),
        ("블로그", '<a href="https://my-commit.tistory.com/" target="_blank" rel="noopener">my-commit.tistory.com</a>'),
        ("학력", "인덕대학교 컴퓨터소프트웨어학과, 2027.02 졸업 예정"),
        ("교육", "대우능력개발원 KDT 수료, 1,024시간 (Spring AI 116시간 포함)"),
    ]) + "</div>")
    s = scr("top", "소개",
            part(who),
            part(side + '<h2 class="vh">프로젝트</h2><ol class="plist">' + rows + "</ol>"),
            cls="home", label="정상연 소개와 프로젝트")
    return dict(file="index.html", nav="소개", c=INK, key="home",
                title="정상연 포트폴리오, AI 에이전트 개발과 백엔드 개발",
                desc="틀리면 안 되는 금액과 장소는 서버가 정하게 만드는 개발자 정상연의 프로젝트: COGI, TripLinker, Agent Office, 월급지킴이, 오몽",
                screens=[s])


def dated(rows):
    return '<ul class="dated">' + "".join(
        f"<li><span>{w}</span><p>{t}" + (f"<em>{o}</em>" if o else "") + "</p></li>" for w, t, o in rows) + "</ul>"


CV = ('<div class="cv">'
      '<div><p class="when">2026.10~2026.11</p><div><h3>고용노동부 미래내일 일경험 (프로젝트형)<span>모바일앱개발협동조합, 팀장(4명)</span></h3>'
      '<p>임금체불 계산 도우미 월급지킴이. <a href="work/wage-guard.html">프로젝트 보기</a></p></div></div>'
      '<div><p class="when">2025.11~2026.08</p><div><h3>대우능력개발원 KDT<span>AI 에이전트 클라우드, 보안코딩 개발자 양성 과정 수료</span></h3>'
      '<p>1,024시간(Spring AI 116시간 포함), Java와 Spring Boot 중심 백엔드 과정. Spring AI로 RAG, Tool Calling, MCP 서버와 클라이언트 실습</p></div></div>'
      '<div><p class="when">2025.04~2025.10<br>(7개월)</p><div><h3>JS무역 상세 페이지, 조립 설명서 제작<span>프리랜서</span></h3>'
      '<p><b>주요 업무</b> 중국어 가구 조립 설명서 한국어판 제작, 양식은 직접 만들고 그림과 편집은 여러 AI 도구 사용. 가구 판매 네이버 쇼핑몰의 상세 페이지와 리뷰 이벤트 페이지 제작과 수정</p>'
      '<p><b>주요 역할</b> 한국어 표기 정리, 한 쪽에 한 단계의 부품과 도면만 넣는 페이지 구성</p>'
      '<p><b>주요 성과</b> 조립 관련 고객 문의 감소, 상세 페이지 수정 뒤 설명이 부족하다는 반응 감소</p></div></div>'
      '<div><p class="when">2024.03~2027.02</p><div><h3>인덕대학교 컴퓨터소프트웨어학과<span>졸업 예정</span></h3></div></div>'
      '</div>')

ACTS = dated([
    ("2024.03~2024.12", "스터디그룹 컴파일러 팀장", ""),
    ("2025.03~2026.12", "전공 동아리 코드어택 회장", "스터디와 코딩 테스트 대비 세션 운영"),
    ("2025.04~2025.12", "스터디그룹 DevUp", "발표와 자료 정리"),
    ("2026.03~2026.12", "PHP 쇼핑몰 개발 프로젝트 전공 멘토", ""),
    ("2026.06~2026.07", "빛나는 인재 AI Re-Local 해커톤 참가", "제주, 아이디어상과 팀원 투표 MVP"),
    ("2026.08~2026.09", "IDU 꿈날개 진로동아리 5NTJ 대표", ""),
    ("2026.09", "2026 대학연합 디지털 신기술 취업캠프 참가", ""),
    ("2026.10", "2026 IDU 꿈날개 진로동아리 경진대회 참가", "최우수상"),
])

AWARDS = dated([
    ("2026.10", "2026 IDU 꿈날개 진로동아리 경진대회 최우수상", "인덕대학교 일자리센터, 고용노동부"),
    ("2026.07", "빛나는 인재 AI Re-Local 해커톤 아이디어상, 팀원 투표 MVP", "제주더큰내일센터, 한국고등직업교육학회"),
    ("2026.06", "컴퓨터소프트웨어학과 웹 프론트엔드 경진대회 최우수상", "인덕대학교"),
    ("2025.12", "AWS 서비스 활용능력 경진대회 최우수상", "인덕대학교"),
    ("2025.12", "2025 Laravel 웹 솔루션 경진대회 금상", "인덕대학교"),
    ("2025.12", "2025 Analyze Festa 데이터 분석 경진대회 데이터시각화상", "인덕대학교"),
    ("2025.06", "온라인쇼핑몰 개발 경진대회 금상", "인덕대학교"),
    ("2024.12", "C++언어 사용 설명서 경진대회 은상", "인덕대학교"),
    ("2024.11", "컴퓨터소프트웨어학과 DBMS 경진대회 금상", "인덕대학교"),
])

CERTS = dated([
    ("2026.05", "정보처리산업기사 <span class=\"nb\">필기 합격</span>", "한국산업인력공단"),
    ("2025.06", "MOS Access Expert", "Microsoft"),
    ("2025.04", "MOS 365 Word Expert", "Microsoft"),
    ("2025.03", "네트워크관리사 2급 <span class=\"nb\">필기 합격</span>", "한국정보통신자격협회"),
])


def _record():
    cert = old("assets/v2/cert-miraenaeil.jpg")
    return [
        scr("career", "경력과 교육",
            part(CV, hd=hd("경력과 교육"), cls="up"),
            part("<h3>활동 8건</h3>" + ACTS, cls="up"),
            cols="7fr 5fr", cls="big"),
        # 12-04b: 수료증 장을 따로 두지 않고 자격증 칸 아래에 둔다(채용 담당자 역: 같은 수료증이 두 장에 반복, 오른쪽 열 아래가 빔)
        scr("awards", "수상과 자격증",
            part("<h3>수상 9건</h3>" + AWARDS, hd=hd("수상과 자격증, 수료증"), cls="up"),
            part("<h3>자격증 2건, 필기 합격 2건</h3>" + CERTS
                 + '<h3 id="certificate">미래내일 일경험 수료증</h3><p class="sm">고용노동부 미래내일 일경험(프로젝트형)을 마치고 받은 수료증입니다. 이 과정에서 팀장으로 임금체불 계산 도우미 월급지킴이를 만들었습니다.</p>'
                 + kv([("과정", "청년 일경험 지원사업, 미래내일 일경험 (프로젝트형), 2026.10~2026.11, 모바일앱개발협동조합"),
                       ("직무 칸", "수료증에는 IT(서비스기획)으로 적혀 있습니다. 이 과정에서 제가 맡은 일은 팀장과 AI 기능 개발, 전체 아키텍처 설계입니다. <a href=\"work/wage-guard.html\">월급지킴이 프로젝트 보기</a>")]),
                 cls="up"),
            part(certfig(cert, "청년 일경험 지원사업 수료증, 생년월일과 발급번호는 가림", "수료증 (생년월일과 발급번호는 가림)"), cls="grow"),
            cols="6fr 5fr 4fr", cls="big"),
    ]


RECORD = dict(file="record.html", nav="경력과 수상", name="경력과 수상", c=INK, key="record",
              title="정상연 경력과 수상, 자격증, 수료증",
              desc="정상연의 경력과 교육, 활동, 수상 9건, 자격증 2건과 필기 합격 2건, 미래내일 일경험 수료증",
              screens=_record())
assert isinstance(RECORD["screens"][0], Scr)
