"""끝 보고와 커밋 검사: 끝_1204최종.md 의 절과 마지막 줄, 전후 그림, 커밋 메시지에 AI 흔적 없음, push 안 됨."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
bad = []
doc = ROOT / "끝_1204최종.md"
if not doc.exists():
    bad.append("끝_1204최종.md 없음")
else:
    t = doc.read_text(encoding="utf-8")
    lines = [ln for ln in t.splitlines() if ln.strip()]
    if lines[-1] != "끝 ":
        bad.append(f"마지막 줄이 「끝 」이 아님: {lines[-1]!r}")
    for sec in ["바뀐 것", "어색", "크기별", "전후", "대표가 정할 것", "하위 일꾼"]:
        if sec not in t:
            bad.append(f"끝 보고에 「{sec}」 절 없음")
    for path in re.findall(r"_작업_1204[\\/][\w가-힣_.\\/]+\.png", t):
        if not (ROOT / path.replace("\\", "/")).exists():
            bad.append(f"전후 그림 없음 {path}")
    if not re.findall(r"_작업_1204[\\/]전후[\\/][\w가-힣_.]+\.png", t):
        bad.append("전후 그림 경로가 보고에 없음")
g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout  # noqa: E731
msg = g("log", "-1", "--format=%B")
if re.search(r"claude|anthropic|co-authored|🤖|\bAI\b|generated", msg, re.I):
    bad.append(f"커밋 메시지에 AI 흔적: {msg.strip()[:80]}")
if g("status", "--porcelain", "--", "index.html", "record.html", "work", "assets/v3", "tools/site_1203").strip():
    bad.append("커밋되지 않은 사이트 파일이 있음")
ahead = g("rev-list", "--count", "origin/main..HEAD").strip()
if ahead == "0":
    bad.append("origin/main 과 같음(커밋이 없거나 push 됨)")
for b in bad:
    print(" ", b)
print("FINAL_OK" if not bad else "FINAL_FAIL")
sys.exit(1 if bad else 0)
