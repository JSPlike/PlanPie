#!/usr/bin/env bash
# PlanPie 검증 파이프라인 — 모든 에이전트·사람 공통의 "완료" 판정 기준
#
# 사용법:
#   bash scripts/verify.sh            # backend + web 전체
#   bash scripts/verify.sh backend    # backend만
#   bash scripts/verify.sh web        # web만
#   VERIFY_BUILD=1 bash scripts/verify.sh   # web 프로덕션 빌드까지 (느림)
#
# 종료 코드: 0 = 전부 통과, 1 = 하나 이상 실패
# 상세 설명: docs/harness/verification.md

set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="${1:-all}"

# Windows 콘솔(cp949)에서 settings_local의 이모지 print가 깨지지 않도록
export PYTHONIOENCODING=utf-8
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings_local}"

RESULTS=()
FAILED=0

run_step() {
  local name="$1" dir="$2"
  shift 2
  echo
  echo "▶ [$name]  (cd ${dir#"$ROOT"/} && $*)"
  if (cd "$dir" && "$@"); then
    RESULTS+=("PASS  $name")
  else
    RESULTS+=("FAIL  $name")
    FAILED=1
  fi
}

find_python() {
  local candidates=(
    "$ROOT/backend/venv/bin/python"
    "$ROOT/backend/venv/Scripts/python.exe"
  )
  for p in "${candidates[@]}"; do
    [ -x "$p" ] && { echo "$p"; return; }
  done
  command -v python3 || command -v python
}

verify_backend() {
  local py
  py="$(find_python)"
  if [ -z "$py" ]; then
    RESULTS+=("FAIL  backend: python을 찾을 수 없음 (backend/venv 생성 필요)")
    FAILED=1
    return
  fi
  echo "backend python: $py  /  settings: $DJANGO_SETTINGS_MODULE"
  run_step "backend: django check"        "$ROOT/backend" "$py" manage.py check
  run_step "backend: migration 누락 검사" "$ROOT/backend" "$py" manage.py makemigrations --check --dry-run
  run_step "backend: tests"               "$ROOT/backend" "$py" manage.py test --noinput
  # 테스트가 0개면 "통과"가 아니라 경고 (검증한 것이 없음)
  local n
  # Django 테스트 탐색 대상(tests.py, tests/test*.py)만 센다 — management command test_api.py 등은 제외
  n="$(cd "$ROOT/backend" && find . -path ./venv -prune -o \( -name 'tests.py' -o -path '*/tests/test*.py' \) -print \
        | xargs grep -l "def test_" 2>/dev/null | wc -l)"
  if [ "$n" -eq 0 ]; then
    RESULTS+=("WARN  backend: 테스트 파일에 test_ 함수가 없음 — 실제로 검증된 것이 없습니다")
  fi
}

verify_web() {
  if [ ! -d "$ROOT/web/node_modules" ]; then
    RESULTS+=("FAIL  web: node_modules 없음 (cd web && npm install 필요)")
    FAILED=1
    return
  fi
  run_step "web: typecheck" "$ROOT/web" npx tsc --noEmit
  # axios 1.x는 ESM이라 CRA jest가 변환하도록 예외 지정
  run_step "web: tests"     "$ROOT/web" env CI=true npx react-scripts test --watchAll=false --passWithNoTests \
    --transformIgnorePatterns "node_modules/(?!axios)/"
  if [ "${VERIFY_BUILD:-0}" = "1" ]; then
    run_step "web: build" "$ROOT/web" npm run build
  fi
}

case "$TARGET" in
  backend) verify_backend ;;
  web)     verify_web ;;
  all)     verify_backend; verify_web ;;
  *) echo "알 수 없는 대상: $TARGET (backend | web | all)"; exit 2 ;;
esac

echo
echo "================ 검증 결과 ================"
for r in "${RESULTS[@]}"; do echo "  $r"; done
echo "==========================================="
if [ "$FAILED" -eq 0 ]; then
  echo "✅ 전체 통과"
else
  echo "❌ 실패 항목이 있습니다 — docs/harness/verification.md의 '실패 해석' 참고"
fi
exit "$FAILED"
