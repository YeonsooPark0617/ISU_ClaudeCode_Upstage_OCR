import sys
import io
import json
import os

sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PRD_FILENAME = "PRD_영수증_지출관리앱.md"
REMINDER = (
    "[PRD 동기화 리마인더] 방금 수정한 내용이 제품 요구사항(기능, API, 데이터 스키마, "
    "UI 흐름, 환경변수, 의존성 등)에 영향을 준다면, 반드시 "
    f"{PRD_FILENAME} 문서에도 같은 내용을 반영했는지 확인하세요. "
    "변경 사항이 PRD와 무관한 단순 리팩토링/포맷팅/주석 수정이라면 무시해도 됩니다."
)

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tool_input = payload.get("tool_input") or {}
file_path = tool_input.get("file_path") or ""
basename = os.path.basename(file_path)

# PRD 자체를 수정하는 경우 리마인더 생략 (정확 매칭 + 안전망: PRD_*.md 패턴)
if basename == PRD_FILENAME or (basename.startswith("PRD_") and basename.endswith(".md")):
    sys.exit(0)

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "PostToolUse",
        "additionalContext": REMINDER,
    }
}))
