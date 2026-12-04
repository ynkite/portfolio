"""AI 티 검사기 둘을 사이트 일곱 쪽에 돌린다. 둘 다 걸린 것이 없으면 AITELL_OK.
  avoid-ai-design detect.mjs: HTML, CSS, JS 원본을 읽어 코드로 알 수 있는 흔한 AI 디자인 꼴(P0, P1)을 찾는다
  deslop check.mjs: 쪽을 브라우저로 열어 같은 칸 셋, 아이콘 타일, 그라데이션 글자 같은 것을 찾는다(deslop-allow 는 까닭이 적힌 것만)"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SK = Path.home() / ".claude-desk" / "skills"
NODE = "node"
ok = True
import os
os.environ.setdefault("CHROME_PATH", r"C:\Program Files\Google\Chrome\Application\chrome.exe")

r = subprocess.run([NODE, str(SK / "avoid-ai-design/scripts/detect.mjs"), "--min=P0", "index.html", "record.html", "work", "assets/v3/site.css", "assets/v3/site.js"],
                   cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
print("avoid-ai-design detect.mjs (P0):", r.stdout.strip()[-1500:], r.stderr.strip()[-500:])
if r.returncode != 0:
    ok = False
r1 = subprocess.run([NODE, str(SK / "avoid-ai-design/scripts/detect.mjs"), "--min=P1", "index.html", "record.html", "work", "assets/v3/site.css", "assets/v3/site.js"],
                    cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
p1 = [ln for ln in r1.stdout.splitlines() if "P1" in ln]
print(f"avoid-ai-design P1 {len(p1)}줄:", "\n".join(p1[:12]))
if r1.returncode != 0:
    ok = False

urls = [f"http://127.0.0.1:8791/{p}.html" for p in ["index", "work/cogi", "work/triplinker", "work/agent-office", "work/wage-guard", "work/omong", "record"]]
r2 = subprocess.run([NODE, str(SK / "deslop/scripts/check.mjs"), *urls], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
print("deslop check.mjs:", r2.stdout.strip()[-3000:], r2.stderr.strip()[-800:])
if r2.returncode != 0:
    ok = False
# no-ai-tell 의 korean_ai_tell: 사이트의 보이는 글 전체를 한 파일로 모아 검사(BLOCK 이 하나라도 있으면 실패)
sys.path.insert(0, str(Path(__file__).parent))
from ledger import chunks, PAGES  # noqa: E402
txt = ROOT / "_작업_1204b" / "site_text.md"
txt.parent.mkdir(exist_ok=True)
txt.write_text("\n".join(c for pg in PAGES for c in chunks((ROOT / f"{pg}.html").read_text(encoding="utf-8"))), encoding="utf-8")
env = dict(os.environ, PYTHONPATH=str(SK / "no-ai-tell"))
r3 = subprocess.run([sys.executable, "-X", "utf8", "-m", "korean_ai_tell", str(txt), "--lang", "ko"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
print("korean_ai_tell:", r3.stdout.strip()[-2500:], r3.stderr.strip()[-500:])
if r3.returncode != 0:
    ok = False
print("AITELL_OK" if ok else "AITELL_FAIL")
sys.exit(0 if ok else 1)
